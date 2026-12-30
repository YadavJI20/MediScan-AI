import {useEffect,useState} from "react";
import {useLocation,useNavigate} from "react-router-dom";
import {api} from "../services/api";
import {PageTitle,Loading,Empty} from "./PrescriptionScanner";
import {useLanguage} from "../LanguageContext";

const tabs=[
 ["alerts","expiryAlerts","/tools/expiry"],
 ["reminders","reminders","/tools/reminders"],
 ["adherence","adherence","/tools/adherence"],
 ["caregiver","caregiver","/tools/caregiver"],
 ["assistant","aiSearch","/tools/ai-search"],
 ["interaction","interaction","/tools/interaction"],
 ["report","report","/tools/report"]
];

export default function HealthTools({defaultTab="alerts"}){
 const {t}=useLanguage();
 const location=useLocation(),navigate=useNavigate();
 const routeTab=tabs.find(x=>location.pathname===x[2])?.[0];
 const [tab,setTab]=useState(routeTab||defaultTab);
 useEffect(()=>setTab(routeTab||defaultTab),[routeTab,defaultTab]);
 const select=(id,path)=>{setTab(id);navigate(path);};
 return <div>
   <PageTitle title={t("healthTools")} sub={t("healthToolsSub")}/>
   <div className="health-tool-grid">
    {tabs.slice(0,5).map(([id,label,path])=><button key={id} className={`tool-shortcut ${tab===id?"selected":""}`} onClick={()=>select(id,path)}><span>{id==="alerts"?"⏰":id==="reminders"?"🔔":id==="adherence"?"✓":id==="caregiver"?"👥":"✦"}</span><b>{t(label)}</b></button>)}
   </div>
   <div className="tabs">{tabs.map(([id,label,path])=><button key={id} className={tab===id?"tab active":"tab"} onClick={()=>select(id,path)}>{t(label)}</button>)}</div>
   {tab==="alerts"&&<ExpiryAlerts/>}
   {tab==="reminders"&&<Reminders/>}
   {tab==="adherence"&&<Adherence/>}
   {tab==="caregiver"&&<Caregivers/>}
   {tab==="assistant"&&<Assistant/>}
   {tab==="interaction"&&<Interaction/>}
   {tab==="report"&&<Report/>}
 </div>
}

function ToolError({message,onRetry}){return <div className="alert tool-error"><span>{message}</span>{onRetry&&<button className="btn small-btn" onClick={onRetry}>Retry</button>}</div>}

function ExpiryAlerts(){
 const {t}=useLanguage(); const[a,setA]=useState([]),[loading,setLoading]=useState(true),[error,setError]=useState("");
 const load=()=>{setLoading(true);setError("");api.expiryAlerts().then(r=>setA(r.alerts||[])).catch(e=>setError(e.message)).finally(()=>setLoading(false))};
 useEffect(load,[]);
 if(loading)return <Loading text="Loading expiry alerts…"/>;
 return <div className="card"><div className="section-head"><div><h3>{t("expiryAlerts")}</h3><small className="muted">Expired and medicines expiring within 30 days.</small></div><button className="btn" onClick={load}>Refresh</button></div>{error?<ToolError message={error} onRetry={load}/>:a.length?a.map(m=><div className="tool-row" key={m.id}><div><b>{m.medicine_name||"Unknown medicine"}</b><small>EXP {m.expiry_date||"Not detected"} · {m.expiry_days_left!=null?`${m.expiry_days_left} day(s)`:t("unknown")}</small></div><span className={`status-badge ${m.expiry_status}`}>{m.expiry_message}</span></div>):<Empty text={t("noAlerts")}/>}</div>
}

function Reminders(){
 const {t}=useLanguage(); const[rows,setRows]=useState([]),[loading,setLoading]=useState(true),[error,setError]=useState("");
 const[form,setForm]=useState({title:"Medicine dose",reminder_time:"09:00",frequency:"Daily",dose:"",refill_date:""});
 const load=()=>{setLoading(true);setError("");api.getReminders().then(r=>setRows(r.reminders||[])).catch(e=>setError(e.message)).finally(()=>setLoading(false))};
 useEffect(load,[]);
 const add=async()=>{if(!form.title.trim()||!form.reminder_time)return;try{await api.createReminder(form);setForm({...form,title:"Medicine dose",dose:"",refill_date:""});load()}catch(e){setError(e.message)}};
 const remove=async id=>{try{await api.deleteReminder(id);load()}catch(e){setError(e.message)}};
 if(loading)return <Loading text="Loading reminders…"/>;
 return <div className="card"><div className="section-head"><div><h3>{t("reminders")}</h3><small className="muted">Create dose and refill reminders.</small></div><button className="btn" onClick={load}>Refresh</button></div>{error&&<ToolError message={error}/>}
 <div className="form-grid"><input placeholder={t("reminderTitle")} value={form.title} onChange={e=>setForm({...form,title:e.target.value})}/><input type="time" value={form.reminder_time} onChange={e=>setForm({...form,reminder_time:e.target.value})}/><input placeholder={t("dose")} value={form.dose} onChange={e=>setForm({...form,dose:e.target.value})}/><input type="date" value={form.refill_date} onChange={e=>setForm({...form,refill_date:e.target.value})}/><select value={form.frequency} onChange={e=>setForm({...form,frequency:e.target.value})}><option>Daily</option><option>Weekly</option><option>As needed</option></select><button className="btn primary" onClick={add}>{t("add")}</button></div>
 {rows.length?rows.map(r=><div className="tool-row" key={r.id}><div><b>{r.title}</b><small>{r.frequency} · {r.dose||"Dose not set"}{r.refill_date?` · Refill ${r.refill_date}`:""}</small></div><strong>{r.reminder_time}</strong><button className="btn danger small-btn" onClick={()=>remove(r.id)}>{t("delete")}</button></div>):<Empty text="No reminders yet. Add your first medicine reminder above."/>}</div>
}

function Adherence(){
 const {t}=useLanguage(); const[data,setData]=useState(null),[loading,setLoading]=useState(true),[error,setError]=useState("");
 const load=()=>{setLoading(true);api.getAdherence().then(setData).catch(e=>setError(e.message)).finally(()=>setLoading(false))};useEffect(load,[]);
 const log=async status=>{try{await api.addAdherence({scheduled_date:new Date().toISOString().slice(0,10),scheduled_time:new Date().toTimeString().slice(0,5),status});load()}catch(e){setError(e.message)}};
 if(loading)return <Loading text="Loading adherence…"/>;
 return <div className="card"><div className="section-head"><div><h3>{t("adherence")}</h3><small className="muted">Track whether scheduled doses were taken or missed.</small></div><button className="btn" onClick={load}>Refresh</button></div>{error&&<ToolError message={error}/>}<div className="adherence-summary"><div><strong>{data?.summary?.rate||0}%</strong><span>Adherence rate</span></div><div><strong>{data?.summary?.taken||0}</strong><span>Taken</span></div><div><strong>{data?.summary?.total||0}</strong><span>Total logs</span></div></div><div className="form-inline"><button className="btn primary" onClick={()=>log("taken")}>{t("logTaken")}</button><button className="btn" onClick={()=>log("missed")}>{t("logMissed")}</button></div>{data?.logs?.slice(0,20).map(x=><div className="tool-row" key={x.id}><div><b>{x.scheduled_date} {x.scheduled_time||""}</b><small>{x.notes||"Dose log"}</small></div><span className={`status-badge ${x.status==="taken"?"valid":"expired"}`}>{x.status}</span></div>)}</div>
}

function Caregivers(){
 const {t}=useLanguage(); const[rows,setRows]=useState([]),[loading,setLoading]=useState(true),[error,setError]=useState("");const[form,setForm]=useState({name:"",relationship:"",email:"",phone:"",permission:"view"});
 const load=()=>{setLoading(true);api.getCaregivers().then(r=>setRows(r.caregivers||[])).catch(e=>setError(e.message)).finally(()=>setLoading(false))};useEffect(load,[]);
 const add=async()=>{if(!form.name.trim())return;try{await api.addCaregiver(form);setForm({name:"",relationship:"",email:"",phone:"",permission:"view"});load()}catch(e){setError(e.message)}};
 const remove=async id=>{try{await api.deleteCaregiver(id);load()}catch(e){setError(e.message)}};
 if(loading)return <Loading text="Loading caregivers…"/>;
 return <div className="card"><div className="section-head"><div><h3>{t("caregiver")}</h3><small className="muted">Store trusted caregiver contact and permission information.</small></div><button className="btn" onClick={load}>Refresh</button></div>{error&&<ToolError message={error}/>}<div className="form-grid"><input placeholder={t("name")} value={form.name} onChange={e=>setForm({...form,name:e.target.value})}/><input placeholder={t("relationship")} value={form.relationship} onChange={e=>setForm({...form,relationship:e.target.value})}/><input placeholder={t("email")} value={form.email} onChange={e=>setForm({...form,email:e.target.value})}/><input placeholder={t("phone")} value={form.phone} onChange={e=>setForm({...form,phone:e.target.value})}/><select value={form.permission} onChange={e=>setForm({...form,permission:e.target.value})}><option value="view">View</option><option value="manage">Manage</option></select><button className="btn primary" onClick={add}>{t("addCaregiver")}</button></div>{rows.length?rows.map(c=><div className="tool-row" key={c.id}><div><b>{c.name}</b><small>{c.relationship||"Caregiver"} · {c.email||"No email"} · {c.phone||"No phone"} · {t("permission")}: {c.permission}</small></div><button className="btn danger small-btn" onClick={()=>remove(c.id)}>{t("remove")}</button></div>):<Empty text="No caregivers added yet."/>}</div>
}

function Assistant(){
 const {t}=useLanguage();const[q,setQ]=useState(""),[r,setR]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState("");
 const suggestions=["Show expired medicines","Show medicines expiring soon","Find paracetamol","Show all medicines"];
 const ask=async(query=q)=>{if(!query.trim())return;setBusy(true);setError("");try{setR(await api.assistant(query.trim()))}catch(e){setError(e.message)}finally{setBusy(false)}};
 return <div className="card"><div className="section-head"><div><h3>{t("aiSearch")}</h3><small className="muted">{t("aiHint")}</small></div></div><div className="ai-search-box"><textarea rows="3" className="grow" placeholder={t("searchPlaceholder")} value={q} onChange={e=>setQ(e.target.value)} onKeyDown={e=>{if((e.ctrlKey||e.metaKey)&&e.key==="Enter")ask()}}/><button className="btn primary" disabled={!q.trim()||busy} onClick={()=>ask()}>{busy?t("searching"):t("ask")}</button></div><div className="suggestion-row">{suggestions.map(s=><button key={s} className="suggestion" onClick={()=>{setQ(s);ask(s)}}>{s}</button>)}</div>{error&&<ToolError message={error}/>} {r&&<div className="assistant-result"><div className="ai-answer"><b>{r.answer}</b>{r.interpretation&&<small>{r.interpretation}</small>}</div>{r.medicines?.map(m=><div className="tool-row" key={m.id}><div><b>{m.medicine_name||"Unknown"}</b><small>{m.composition||"Composition not detected"} · {m.manufacturer||"Manufacturer n/a"} · Batch {m.batch_number||"n/a"}</small></div><span className={`status-badge ${m.expiry_status}`}>{m.expiry_message}</span></div>)}</div>}</div>
}

function Report(){
 const {t}=useLanguage();const[r,setR]=useState(null),[error,setError]=useState("");useEffect(()=>{api.doctorReport().then(x=>setR(x.report)).catch(e=>setError(e.message))},[]);
 if(error)return <ToolError message={error}/>;if(!r)return <Loading text="Generating report…"/>;
 return <div className="card report-card"><div className="report-actions"><button className="btn primary" onClick={()=>window.print()}>Print / Save PDF</button></div><h3>{t("reportTitle")}</h3><p>Generated: {r.generated_on}</p><h4>Saved medicines</h4>{r.medicines.map(m=><div className="tool-row" key={m.id}><span>{m.medicine_name||"Unknown"} · {m.strength||"Strength n/a"}</span><span>EXP {m.expiry_date||"n/a"}</span></div>)}<h4>Saved prescriptions</h4>{r.documents.map(d=><div className="tool-row" key={d.id}><span>{d.filename}</span><span>{d.prescription_date||"Date n/a"}</span></div>)}</div>
}

function Interaction(){
 const[names,setNames]=useState("warfarin, ibuprofen"),[r,setR]=useState(null),[busy,setBusy]=useState(false),[error,setError]=useState("");
 const check=async()=>{
  const list=names.split(",").map(x=>x.trim()).filter(Boolean);
  if(list.length<2){setError("Enter at least two medicine names.");return;}
  setBusy(true);setError("");setR(null);
  try{setR(await api.interactionCheck(list))}
  catch(e){setError(e.message)}
  finally{setBusy(false)}
 };
 return <div className="card">
  <div className="section-head"><div><h3>Drug interaction checker</h3><small className="muted">Offline educational screening with severity and interaction details.</small></div></div>
  <div className="form-inline"><input className="grow" value={names} onChange={e=>setNames(e.target.value)} placeholder="medicine 1, medicine 2, medicine 3"/><button className="btn primary" onClick={check} disabled={busy}>{busy?"Checking…":"Check interactions"}</button></div>
  <p className="hint">Examples: warfarin + ibuprofen, sildenafil + nitroglycerin, sertraline + tramadol.</p>
  {error&&<ToolError message={error}/>}
  {r&&<div className="interaction-result">
   <div className={`ai-answer ${r.risk_level||"none"}`}><b>Risk screening: {(r.risk_level||"none").toUpperCase()}</b><small>{r.findings?.length?`${r.findings.length} potential finding(s) detected.`:"No configured interaction rule matched."}</small></div>
   {r.findings?.length?r.findings.map((x,i)=><div className="alert" key={i}><b>{x.medicines.join(" + ")}</b> · {x.severity}<br/>{x.message}</div>):<p className="muted">No configured interaction rule matched these names. This does not prove that no interaction exists.</p>}
   <small className="muted">{r.note}</small>
  </div>}
 </div>
}
