import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, saveToken } from "../services/api";

export default function Login({ onLogin }) {
  const navigate = useNavigate(); const [form, setForm] = useState({email:"", password:""}); const [error,setError]=useState(""); const [loading,setLoading]=useState(false);
  const submit=async(e)=>{e.preventDefault();setError("");setLoading(true);try{const r=await api.login(form);saveToken(r.access_token);const p=await api.profile();onLogin(p.user);navigate("/",{replace:true});}catch(err){setError(err.message);}finally{setLoading(false);}};
  return <AuthShell title="Welcome back" subtitle="Sign in to your MediScan AI workspace"><form className="auth-form" onSubmit={submit}><Field label="Email" type="email" value={form.email} onChange={v=>setForm({...form,email:v})}/><Field label="Password" type="password" value={form.password} onChange={v=>setForm({...form,password:v})}/>{error&&<div className="alert">{error}</div>}<button className="btn primary full" disabled={loading}>{loading?"Signing in…":"Sign in"}</button></form><p className="auth-switch">Don't have an account? <Link to="/register">Create one</Link></p></AuthShell>;
}
function AuthShell({title,subtitle,children}){return <div className="auth-page"><div className="auth-card"><div className="logo logo-dark"><span>✚</span><strong>MediScan</strong><em>AI</em></div><h2>{title}</h2><p className="muted">{subtitle}</p>{children}</div></div>}
export function Field({label,type="text",value,onChange,placeholder}){return <label className="field-control"><span>{label}</span><input type={type} value={value} placeholder={placeholder} onChange={e=>onChange(e.target.value)} required/></label>}
