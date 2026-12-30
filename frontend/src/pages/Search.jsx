import {useEffect,useState} from "react";
import {api} from "../services/api";
import {PageTitle,Loading,Empty} from "./PrescriptionScanner";
import {useLanguage} from "../LanguageContext";

export default function Search(){
 const {t}=useLanguage();
 const[q,setQ]=useState(""),[mode,setMode]=useState("ai"),[results,setResults]=useState([]),[loading,setLoading]=useState(false),[error,setError]=useState(""),[answer,setAnswer]=useState("");
 const run=async(query=q)=>{if(!query.trim())return;setLoading(true);setError("");try{if(mode==="ai"){const r=await api.assistant(query.trim());setResults(r.medicines||[]);setAnswer(r.answer||"")}else{const r=await api.searchMedicines(query.trim());setResults(r.medicines||[]);setAnswer("")}}catch(e){setError(e.message);setResults([])}finally{setLoading(false)}};
 useEffect(()=>{if(!q.trim()){setResults([]);setAnswer("");return}const timer=setTimeout(()=>run(q),400);return()=>clearTimeout(timer)},[q,mode]);
 const suggestions=["Show expired medicines","Show medicines expiring soon","Find paracetamol","Show all medicines"];
 return <div><PageTitle title={t("search")} sub={t("aiHint")}/>
 <div className="search-mode"><button className={mode==="ai"?"tab active":"tab"} onClick={()=>setMode("ai")}>✦ {t("aiSearch")}</button><button className={mode==="exact"?"tab active":"tab"} onClick={()=>setMode("exact")}>⌕ Exact Search</button></div>
 <div className="searchbar large"><span>⌕</span><input autoFocus value={q} onChange={e=>setQ(e.target.value)} onKeyDown={e=>{if(e.key==="Enter")run()}} placeholder={t("searchPlaceholder")}/><button className="btn primary" onClick={()=>run()} disabled={!q.trim()||loading}>{loading?t("searching"):t("ask")}</button></div>
 <div className="suggestion-row">{suggestions.map(s=><button className="suggestion" key={s} onClick={()=>{setQ(s);run(s)}}>{s}</button>)}</div>
 {error&&<div className="alert">{error}</div>}{loading?<Loading text={t("searching")}/>:<>{answer&&<div className="card ai-answer"><b>{answer}</b></div>}{q&&results.length?<div className="medicine-grid">{results.map(m=><div className="medicine-card" key={m.id}><div className="pill">💊</div><div><h3>{m.medicine_name||"Unknown medicine"}</h3><p>{m.composition||"Composition not detected"}</p><small>{m.manufacturer||"Manufacturer n/a"} · Batch {m.batch_number||"n/a"} · EXP {m.expiry_date||"n/a"}</small><div><span className={`status-badge ${m.expiry_status}`}>{m.expiry_message}</span></div></div></div>)}</div>:q&&!answer?<div className="card"><Empty text={t("noResults")}/></div>:!q?<div className="card"><Empty text={t("startSearch")}/></div>:null}</>}</div>
}
