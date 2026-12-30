import {useEffect,useState} from "react";
import {Link} from "react-router-dom";
import {api} from "../services/api";

export default function Dashboard(){
 const[stats,setStats]=useState(null),[alerts,setAlerts]=useState([]),[error,setError]=useState("");
 useEffect(()=>{
   Promise.all([api.dashboardStats(),api.expiryAlerts()])
     .then(([s,a])=>{setStats(s.stats);setAlerts(a.alerts||[])})
     .catch(e=>setError(e.message));
 },[]);
 return <div>
  <section className="hero">
   <div><span className="eyebrow">AI-powered OCR + structured records</span>
    <h2>Turn prescriptions and medicine labels into organized health records.</h2>
    <p>OCR, regex extraction, expiry monitoring and optional LLM extraction/search work together while keeping you in control of corrections.</p>
    <div className="hero-actions"><Link className="btn primary" to="/scan/prescription">Scan prescription →</Link><Link className="btn ghost" to="/scan/medicine">Scan medicine</Link></div>
   </div><div className="hero-symbol">✚</div>
  </section>
  {error&&<div className="alert">{error}</div>}
  <div className="stats-grid">
   <Stat to="/prescriptions" icon="▤" value={stats?.documents??"—"} label="Prescriptions"/>
   <Stat to="/medicines" icon="▦" value={stats?.medicines??"—"} label="Medicine scans"/>
   <Stat to="/tools/expiry" icon="!" value={stats?.expired??"—"} label="Expired / alerts"/>
  </div>
  <div className="dashboard-grid">
   <div className="card"><div className="section-head"><h3>Expiry alerts</h3><Link className="text-link" to="/tools/expiry">Manage →</Link></div>
    {alerts.length?alerts.slice(0,5).map(m=><Link className="tool-row" style={{textDecoration:"none"}} to={`/medicines/${m.id}`} key={m.id}><div><b>{m.medicine_name||"Unknown medicine"}</b><small>EXP {m.expiry_date||"Not detected"}</small></div><span className={`status-badge ${m.expiry_status}`}>{m.expiry_message}</span></Link>):<p className="muted">No expired or near-expiry medicine detected.</p>}
   </div>
   <div className="card"><div className="section-head"><h3>Quick actions</h3></div>
    <div className="quick-grid">
     <Quick to="/scan/prescription" icon="📄" title="Scan prescription" text="Extract patient and medicine data"/>
     <Quick to="/scan/medicine" icon="💊" title="Scan medicine" text="Extract batch, MFG, EXP and composition"/>
     <Quick to="/medicines" icon="🗂" title="Medicine library" text="Open, correct or delete scans"/>
     <Quick to="/tools/ai-search" icon="✦" title="AI search" text="Ask questions about saved medicines"/>
     <Quick to="/tools/interaction" icon="⚕" title="Interaction checker" text="Screen medicine combinations"/>
     <Quick to="/tools/report" icon="📋" title="Doctor report" text="Open a printable health report"/>
    </div>
   </div>
  </div>
  <div className="card"><div className="section-head"><h3>Health tools</h3><Link className="text-link" to="/tools">Open all →</Link></div>
   <div className="suggestion-row">
    <Link className="suggestion" to="/tools/expiry">Expiry alerts</Link>
    <Link className="suggestion" to="/tools/reminders">Reminders</Link>
    <Link className="suggestion" to="/tools/adherence">Adherence</Link>
    <Link className="suggestion" to="/tools/caregiver">Family / caregiver</Link>
   </div>
  </div>
 </div>
}
function Stat({to,icon,value,label}){return <Link to={to} className="card stat" style={{textDecoration:"none"}}><div className="stat-icon">{icon}</div><div><strong>{value}</strong><span>{label}</span></div></Link>}
function Quick({to,icon,title,text}){return <Link to={to} className="quick"><span>{icon}</span><b>{title}</b><small>{text}</small></Link>}
