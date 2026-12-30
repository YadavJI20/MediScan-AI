from datetime import date
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from sqlalchemy import or_
from database.db import db
from models.scanned_medicine import ScannedMedicine
from models.document import Document
from models.reminder import MedicineReminder
from models.adherence import AdherenceLog
from models.caregiver import Caregiver
from services.medicine_utils import add_expiry_info
from services.interaction_checker import check_interactions
from services.llm_service import ai_assistant_answer

features_bp=Blueprint("features",__name__)

def uid(): return int(get_jwt_identity())

def med_json(m):
    return add_expiry_info({"id":m.id,"medicine_name":m.medicine_name,"composition":m.composition,
      "manufacturer":m.manufacturer,"strength":m.strength,"batch_number":m.batch_number,
      "manufacturing_date":m.manufacturing_date,"expiry_date":m.expiry_date})

@features_bp.route("/dashboard-stats")
@jwt_required()
def dashboard_stats():
    meds=ScannedMedicine.query.filter_by(user_id=uid()).all()
    docs=Document.query.filter_by(user_id=uid()).count()
    statuses=[med_json(m)["expiry_status"] for m in meds]
    return {"status":"success","stats":{
        "documents":docs,"medicines":len(meds),
        "expired":statuses.count("expired"),"near_expiry":statuses.count("near_expiry"),
        "valid":statuses.count("valid"),"unknown_expiry":statuses.count("unknown")
    }},200

@features_bp.route("/expiry-alerts")
@jwt_required()
def expiry_alerts():
    meds=ScannedMedicine.query.filter_by(user_id=uid()).all()
    alerts=[med_json(m) for m in meds if med_json(m)["expiry_status"] in ("expired","near_expiry")]
    alerts.sort(key=lambda x: (x["expiry_status"]!="expired", x["expiry_days_left"] if x["expiry_days_left"] is not None else 999999))
    return {"status":"success","alerts":alerts},200

@features_bp.route("/reminders",methods=["GET","POST"])
@jwt_required()
def reminders():
    u=uid()
    if request.method=="GET":
        rows=MedicineReminder.query.filter_by(user_id=u).order_by(MedicineReminder.reminder_time).all()
        return {"status":"success","reminders":[{
          "id":r.id,"medicine_id":r.medicine_id,"title":r.title,"reminder_time":r.reminder_time,
          "frequency":r.frequency,"dose":r.dose,"refill_date":r.refill_date,"enabled":r.enabled
        } for r in rows]},200
    d=request.get_json(silent=True) or {}
    if not d.get("title") or not d.get("reminder_time"):
        return {"status":"error","message":"Title and reminder time are required"},400
    if d.get("medicine_id") and not ScannedMedicine.query.filter_by(id=int(d["medicine_id"]),user_id=u).first():
        return {"status":"error","message":"Medicine not found"},404
    r=MedicineReminder(user_id=u,medicine_id=d.get("medicine_id"),title=str(d["title"]).strip(),
       reminder_time=str(d["reminder_time"]).strip(),frequency=str(d.get("frequency","Daily")),
       dose=d.get("dose"),refill_date=d.get("refill_date"),enabled=bool(d.get("enabled",True)))
    db.session.add(r); db.session.commit()
    return {"status":"success","reminder":{"id":r.id,"title":r.title,"reminder_time":r.reminder_time,"frequency":r.frequency,"dose":r.dose,"refill_date":r.refill_date,"enabled":r.enabled}},201

@features_bp.route("/reminders/<int:rid>",methods=["PUT","DELETE"])
@jwt_required()
def reminder_detail(rid):
    r=MedicineReminder.query.filter_by(id=rid,user_id=uid()).first()
    if not r:return {"status":"error","message":"Reminder not found"},404
    if request.method=="DELETE":
        db.session.delete(r);db.session.commit();return {"status":"success"},200
    d=request.get_json(silent=True) or {}
    for k in ("title","reminder_time","frequency","dose","refill_date","enabled"):
        if k in d:setattr(r,k,d[k])
    db.session.commit();return {"status":"success","message":"Reminder updated"},200

@features_bp.route("/adherence",methods=["GET","POST"])
@jwt_required()
def adherence():
    u=uid()
    if request.method=="POST":
        d=request.get_json(silent=True) or {}
        if not d.get("scheduled_date") or not d.get("status"):
            return {"status":"error","message":"scheduled_date and status are required"},400
        r=AdherenceLog(user_id=u,medicine_id=d.get("medicine_id"),scheduled_date=d["scheduled_date"],
            scheduled_time=d.get("scheduled_time"),status=d["status"],notes=d.get("notes"))
        db.session.add(r);db.session.commit()
        return {"status":"success","id":r.id},201
    rows=AdherenceLog.query.filter_by(user_id=u).order_by(AdherenceLog.scheduled_date.desc()).limit(100).all()
    total=len(rows); taken=sum(r.status=="taken" for r in rows)
    return {"status":"success","summary":{"total":total,"taken":taken,"rate":round(taken*100/total,1) if total else 0},
      "logs":[{"id":r.id,"medicine_id":r.medicine_id,"scheduled_date":r.scheduled_date,"scheduled_time":r.scheduled_time,"status":r.status,"notes":r.notes} for r in rows]},200

@features_bp.route("/caregivers",methods=["GET","POST"])
@jwt_required()
def caregivers():
    u=uid()
    if request.method=="POST":
        d=request.get_json(silent=True) or {}
        if not d.get("name"):return {"status":"error","message":"Caregiver name is required"},400
        c=Caregiver(user_id=u,name=d["name"],email=d.get("email"),phone=d.get("phone"),
          relationship=d.get("relationship"),permission=d.get("permission","view"))
        db.session.add(c);db.session.commit()
        return {"status":"success","id":c.id},201
    rows=Caregiver.query.filter_by(user_id=u).all()
    return {"status":"success","caregivers":[{"id":c.id,"name":c.name,"email":c.email,"phone":c.phone,"relationship":c.relationship,"permission":c.permission} for c in rows]},200

@features_bp.route("/caregivers/<int:cid>",methods=["DELETE"])
@jwt_required()
def caregiver_delete(cid):
    c=Caregiver.query.filter_by(id=cid,user_id=uid()).first()
    if not c:return {"status":"error","message":"Caregiver not found"},404
    db.session.delete(c);db.session.commit();return {"status":"success"},200

@features_bp.route("/assistant",methods=["POST"])
@jwt_required()
def assistant():
    """Hybrid AI search: deterministic retrieval first, optional LLM explanation second."""
    from difflib import SequenceMatcher
    import re

    q=(request.get_json(silent=True) or {}).get("query","").strip()
    if not q:
        return {"status":"error","message":"Query is required"},400

    meds=ScannedMedicine.query.filter_by(user_id=uid()).all()
    normalized=q.lower()
    stop={"show","find","search","give","me","my","the","all","medicine","medicines","drug","drugs",
          "list","please","what","which","are","is","for","of","with","saved","scan","scans","tell"}
    tokens=[x for x in re.findall(r"[a-z0-9./_-]+",normalized) if x not in stop and len(x)>1]

    records=[med_json(m) for m in meds]
    if any(x in normalized for x in ("expired","already expired","past expiry")):
        records=[m for m in records if m["expiry_status"]=="expired"]
        intent="expired medicines"
    elif any(x in normalized for x in ("near expiry","near-expiry","expiring soon","expire soon","expiring")):
        records=[m for m in records if m["expiry_status"]=="near_expiry"]
        intent="medicines expiring soon"
    elif any(x in normalized for x in ("valid","not expired")):
        records=[m for m in records if m["expiry_status"]=="valid"]
        intent="valid medicines"
    elif any(x in normalized for x in ("unknown expiry","expiry unknown","no expiry")):
        records=[m for m in records if m["expiry_status"]=="unknown"]
        intent="medicines with unknown expiry"
    else:
        intent="medicine search"

        def score(m):
            fields=[
                (m.get("medicine_name") or "",8),(m.get("composition") or "",6),
                (m.get("manufacturer") or "",5),(m.get("batch_number") or "",6),
                (m.get("strength") or "",4),(m.get("expiry_date") or "",4),
                (m.get("manufacturing_date") or "",4),(m.get("extracted_text") or "",2),
            ]
            total=0
            for token in tokens:
                for value,weight in fields:
                    vv=value.lower()
                    if token in vv: total+=weight
                    elif vv and SequenceMatcher(None,token,vv).ratio()>=0.84: total+=max(1,weight//2)
            return total

        if tokens:
            ranked=[(score(m),m) for m in records]
            records=[m for sc,m in sorted(ranked,key=lambda x:x[0],reverse=True) if sc>0]
        else:
            records=sorted(records,key=lambda x:x.get("created_at") or "",reverse=True)

    month_match=re.search(r"\b(0?[1-9]|1[0-2])\s*[/.-]\s*(20\d{2})\b",normalized)
    if month_match and records:
        mm=f"{int(month_match.group(1)):02d}"; yy=month_match.group(2)
        records=[m for m in records if f"{mm}/{yy}" in (m.get("expiry_date") or "").replace("-","/")]

    if records:
        answer=f"I found {len(records)} saved medicine scan(s) matching your search." if intent=="medicine search" else f"I found {len(records)} {intent}."
    else:
        answer="No saved medicine matched that request. Try a medicine name, composition, manufacturer, batch number, expiry month, or 'show expired medicines'."

    ai=None
    try:
        ai=ai_assistant_answer(q, records)
    except Exception as exc:
        print("AI assistant fallback:", exc)

    return {
        "status":"success",
        "answer": (ai or {}).get("answer") or answer,
        "interpretation":intent,
        "count":len(records),
        "medicines":records,
        "ai_used":bool(ai),
        "highlights":(ai or {}).get("highlights",[]),
        "suggestions":["Show expired medicines","Show medicines expiring soon","Find paracetamol"]
    },200

@features_bp.route("/prescription-summary/<int:document_id>")
@jwt_required()
def prescription_summary(document_id):
    d=Document.query.filter_by(id=document_id,user_id=uid()).first()
    if not d:return {"status":"error","message":"Document not found"},404
    # Summary is intentionally descriptive; it does not invent diagnoses or treatment advice.
    text=(d.extracted_text or "").strip()
    return {"status":"success","summary":{
      "patient_name":d.patient_name,"prescription_date":d.prescription_date,
      "text_preview":text[:1200],"note":"This is an OCR-based summary. Confirm all medical details with the original prescription."
    }},200

@features_bp.route("/doctor-report")
@jwt_required()
def doctor_report():
    u=uid(); meds=ScannedMedicine.query.filter_by(user_id=u).order_by(ScannedMedicine.created_at.desc()).all()
    docs=Document.query.filter_by(user_id=u).order_by(Document.created_at.desc()).all()
    return {"status":"success","report":{
      "generated_on":date.today().isoformat(),
      "medicines":[med_json(m) for m in meds],
      "documents":[{"id":d.id,"filename":d.filename,"patient_name":d.patient_name,"prescription_date":d.prescription_date} for d in docs]
    }},200

@features_bp.route("/interaction-check",methods=["POST"])
@jwt_required()
def interaction_check():
    d=request.get_json(silent=True) or {}
    names=[str(x).strip() for x in d.get("medicines",[]) if str(x).strip()]
    if len(names)<2:
        return {"status":"error","message":"Enter at least two medicine names"},400

    findings=check_interactions(names)
    return {
        "status":"success",
        "medicines":names,
        "findings":findings,
        "matches":[x["message"] for x in findings],
        "risk_level":(
            "high" if any(x["severity"]=="high" for x in findings)
            else "moderate" if findings else "none"
        ),
        "note":"Educational screening only. This offline database is not complete and cannot rule out an interaction. Verify medicines, doses and combinations with a pharmacist or doctor."
    },200
