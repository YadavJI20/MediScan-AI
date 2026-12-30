import os
from datetime import datetime
from flask import Blueprint, request
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from sqlalchemy import or_
from database.db import db
from models.scanned_medicine import ScannedMedicine
from services.ocr import extract_text
from services.medicine_parser import parse_medicine
from services.medicine_utils import add_expiry_info
from services.llm_service import structured_extract

medicine_bp = Blueprint("medicine", __name__)
ALLOWED_EXTENSIONS = {"jpg","jpeg","png"}
UPLOAD_FOLDER = "uploads"

def allowed_file(filename):
    return bool(filename and "." in filename and filename.rsplit(".",1)[1].lower() in ALLOWED_EXTENSIONS)

def serialize(m):
    return add_expiry_info({
        "id":m.id,"medicine_name":m.medicine_name,"composition":m.composition,
        "manufacturer":m.manufacturer,"strength":m.strength,"batch_number":m.batch_number,
        "manufacturing_date":m.manufacturing_date,"expiry_date":m.expiry_date,
        "filename":m.filename,"file_path":m.file_path,"extracted_text":m.extracted_text,
        "created_at":m.created_at.isoformat() if m.created_at else None
    })

@medicine_bp.route("/upload-medicine", methods=["POST"])
@jwt_required()
def upload_medicine():
    user_id = get_jwt_identity()
    if "file" not in request.files:
        return {"status":"error","message":"Medicine image is required"},400
    file=request.files["file"]
    if not file or not file.filename:
        return {"status":"error","message":"No file selected"},400
    if not allowed_file(file.filename):
        return {"status":"error","message":"Only JPG, JPEG and PNG images are allowed"},400
    folder=os.path.join(UPLOAD_FOLDER,str(user_id),"medicines")
    os.makedirs(folder,exist_ok=True)
    original=secure_filename(file.filename)
    ext=original.rsplit(".",1)[1].lower()
    filename=f"medicine_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}.{ext}"
    path=os.path.join(folder,filename)
    file.save(path)
    try:
        extracted=extract_text(path)
        parsed=parse_medicine(extracted)
        # Optional LLM improves missing fields; regex/OCR remains the source of truth otherwise.
        llm=structured_extract(extracted) or {}
        for key in ("medicine_name","composition","manufacturer","strength","batch_number","manufacturing_date","expiry_date"):
            if not parsed.get(key) and llm.get(key):
                parsed[key]=str(llm[key]).strip()
        m=ScannedMedicine(user_id=int(user_id), filename=filename, file_path=path, extracted_text=extracted, **parsed)
        db.session.add(m); db.session.commit()
        return {"status":"success","message":"Medicine image processed successfully","medicine":serialize(m)},201
    except Exception as e:
        db.session.rollback()
        if os.path.exists(path):
            try: os.remove(path)
            except OSError: pass
        print("Medicine processing error:",e)
        return {"status":"error","message":"Failed to process medicine image"},500

@medicine_bp.route("/my-medicines", methods=["GET"])
@jwt_required()
def get_my_medicines():
    uid=int(get_jwt_identity())
    medicines=ScannedMedicine.query.filter_by(user_id=uid).order_by(ScannedMedicine.created_at.desc()).all()
    result=[serialize(m) for m in medicines]
    return {"status":"success","count":len(result),"medicines":result},200

@medicine_bp.route("/medicine/<int:medicine_id>", methods=["GET"])
@jwt_required()
def get_medicine(medicine_id):
    uid=int(get_jwt_identity())
    m=ScannedMedicine.query.filter_by(id=medicine_id,user_id=uid).first()
    if not m: return {"status":"error","message":"Medicine not found"},404
    return {"status":"success","medicine":serialize(m)},200

@medicine_bp.route("/medicine/<int:medicine_id>", methods=["PUT"])
@jwt_required()
def update_medicine(medicine_id):
    uid=int(get_jwt_identity())
    m=ScannedMedicine.query.filter_by(id=medicine_id,user_id=uid).first()
    if not m: return {"status":"error","message":"Medicine not found"},404
    data=request.get_json(silent=True) or {}
    allowed={"medicine_name","composition","manufacturer","strength","batch_number","manufacturing_date","expiry_date","extracted_text"}
    for key in allowed:
        if key in data:
            setattr(m,key, str(data[key]).strip() if data[key] is not None else None)
    try:
        db.session.commit()
        return {"status":"success","message":"Medicine updated successfully","medicine":serialize(m)},200
    except Exception:
        db.session.rollback()
        return {"status":"error","message":"Failed to update medicine"},500

@medicine_bp.route("/search-medicines", methods=["GET"])
@jwt_required()
def search_medicines():
    uid=int(get_jwt_identity()); q=request.args.get("q","").strip()
    if not q: return {"status":"success","count":0,"medicines":[]},200
    p=f"%{q}%"
    medicines=ScannedMedicine.query.filter(
        ScannedMedicine.user_id==uid,
        or_(ScannedMedicine.medicine_name.ilike(p),ScannedMedicine.manufacturer.ilike(p),
            ScannedMedicine.batch_number.ilike(p),ScannedMedicine.composition.ilike(p),
            ScannedMedicine.strength.ilike(p),ScannedMedicine.expiry_date.ilike(p))
    ).order_by(ScannedMedicine.created_at.desc()).all()
    result=[serialize(m) for m in medicines]
    return {"status":"success","count":len(result),"medicines":result},200

@medicine_bp.route("/medicine/<int:medicine_id>", methods=["DELETE"])
@jwt_required()
def delete_medicine(medicine_id):
    uid=int(get_jwt_identity())
    m=ScannedMedicine.query.filter_by(id=medicine_id,user_id=uid).first()
    if not m: return {"status":"error","message":"Medicine not found"},404
    try:
        if os.path.exists(m.file_path): os.remove(m.file_path)
        db.session.delete(m); db.session.commit()
        return {"status":"success","message":"Medicine deleted successfully"},200
    except Exception as e:
        db.session.rollback(); print("Delete medicine error:",e)
        return {"status":"error","message":"Failed to delete medicine"},500
