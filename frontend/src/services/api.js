const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:5000").replace(/\/$/, "");

async function request(path, options={}) {
  const headers = new Headers(options.headers || {});
  const token=localStorage.getItem("mediscan_token");
  if(token) headers.set("Authorization",`Bearer ${token}`);
  const response=await fetch(`${API_BASE_URL}${path}`,{...options,headers});
  const type=response.headers.get("content-type")||"";
  const data=type.includes("application/json")?await response.json():await response.text();
  if(!response.ok){
    if(response.status===401){localStorage.removeItem("mediscan_token");window.dispatchEvent(new Event("mediscan:unauthorized"));}
    const msg=typeof data==="object"&&data?.message?data.message:`Request failed (${response.status})`;
    const err=new Error(msg);err.status=response.status;err.data=data;throw err;
  }
  return data;
}
const json=body=>({method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
const put=body=>({method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify(body)});
const form=file=>{const fd=new FormData();fd.append("file",file);return fd;};

export const api={
 baseUrl:API_BASE_URL,
 register:b=>request("/register",json(b)),login:b=>request("/login",json(b)),profile:()=>request("/profile"),
 uploadDocument:file=>request("/upload-document",{method:"POST",body:form(file)}),
 processDocument:filename=>{const fd=new FormData();fd.append("filename",filename);return request("/process-document",{method:"POST",body:fd});},
 getDocuments:()=>request("/my-documents"),getDocument:id=>request(`/document/${id}`),
 uploadMedicine:file=>request("/upload-medicine",{method:"POST",body:form(file)}),
 getMedicines:()=>request("/my-medicines"),getMedicine:id=>request(`/medicine/${id}`),
 updateMedicine:(id,b)=>request(`/medicine/${id}`,put(b)),searchMedicines:q=>request(`/search-medicines?q=${encodeURIComponent(q)}`),
 deleteMedicine:id=>request(`/medicine/${id}`,{method:"DELETE"}),
 dashboardStats:()=>request("/dashboard-stats"),expiryAlerts:()=>request("/expiry-alerts"),
 getReminders:()=>request("/reminders"),createReminder:b=>request("/reminders",json(b)),
 updateReminder:(id,b)=>request(`/reminders/${id}`,put(b)),deleteReminder:id=>request(`/reminders/${id}`,{method:"DELETE"}),
 getAdherence:()=>request("/adherence"),addAdherence:b=>request("/adherence",json(b)),
 getCaregivers:()=>request("/caregivers"),addCaregiver:b=>request("/caregivers",json(b)),
 deleteCaregiver:id=>request(`/caregivers/${id}`,{method:"DELETE"}),
 assistant:q=>request("/assistant",json({query:q})),
 prescriptionSummary:id=>request(`/prescription-summary/${id}`),
 doctorReport:()=>request("/doctor-report"),interactionCheck:medicines=>request("/interaction-check",json({medicines}))
};
export function saveToken(token){localStorage.setItem("mediscan_token",token)}
export function getToken(){return localStorage.getItem("mediscan_token")}
export function clearToken(){localStorage.removeItem("mediscan_token")}
