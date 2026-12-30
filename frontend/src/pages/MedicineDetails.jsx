import {useEffect,useState} from "react";
import {Link,useNavigate,useParams} from "react-router-dom";
import {api} from "../services/api";
import {PageTitle,Loading,Value} from "./PrescriptionScanner";

export default function MedicineDetails(){
 const {id}=useParams(), navigate=useNavigate(); const [m,setM]=useState(null),[edit,setEdit]=useState(false),[form,setForm]=useState({}),[error,setError]=useState(""),[busy,setBusy]=useState(false);
 useEffect(()=>{api.getMedicine(id).then(r=>{setM(r.medicine);setForm(r.medicine)}).catch(e=>setError(e.message))},[id]);
 const save=async()=>{setBusy(true);setError("");try{const r=await api.updateMedicine(id,form);setM(r.medicine);setForm(r.medicine);setEdit(false)}catch(e){setError(e.message)}finally{setBusy(false)}};
 const remove=async()=>{if(!window.confirm("Delete this medicine scan?"))return;try{await api.deleteMedicine(id);navigate("/medicines")}catch(e){setError(e.message)}};
 if(!m&&!error)return <Loading text="Loading medicine…"/>;
 return <div><PageTitle title="Medicine details" sub={m?.medicine_name||"Saved medicine scan"} actions={<Link className="btn" to="/medicines">← Back</Link>}/>
 {error&&<div className="alert">{error}</div>}
 {m&&<div className="card detail-card"><div className="detail-head"><div><h2>{m.medicine_name||"Medicine name not detected"}</h2><p>{m.manufacturer||"Manufacturer not detected"}</p></div><span className={`status-badge ${m.expiry_status}`}>{m.expiry_message}</span></div>
 {edit?<div className="edit-grid">{["medicine_name","composition","manufacturer","strength","batch_number","manufacturing_date","expiry_date"].map(k=><label key={k}><span>{k.replaceAll("_"," ")}</span><input value={form[k]||""} onChange={e=>setForm({...form,[k]:e.target.value})}/></label>)}</div>:
 <><div className="data-grid"><Value label="Composition" value={m.composition}/><Value label="Strength" value={m.strength}/><Value label="Batch number" value={m.batch_number}/><Value label="Manufacturing date" value={m.manufacturing_date}/><Value label="Expiry date" value={m.expiry_date}/><Value label="File" value={m.filename}/></div>
 <div className="info-note">Expiry status is calculated from the detected expiry date. Always verify medicine information against the original pack.</div></>}
 <div className="detail-actions">{edit?<><button className="btn primary" onClick={save} disabled={busy}>{busy?"Saving…":"Save correction"}</button><button className="btn" onClick={()=>{setForm(m);setEdit(false)}}>Cancel</button></>:<button className="btn" onClick={()=>setEdit(true)}>✎ Correct OCR result</button>}<button className="btn danger" onClick={remove}>Delete scan</button></div>
 <details><summary>Raw OCR text</summary><pre>{m.extracted_text||"No OCR text returned."}</pre></details></div>}</div>
}
