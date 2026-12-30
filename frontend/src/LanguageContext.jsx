import {createContext,useContext,useEffect,useMemo,useState} from "react";

const dictionaries={
  en:{
    dashboard:"Dashboard", prescriptions:"Prescriptions", medicines:"Medicines",
    scanMedicine:"Scan Medicine", scanPrescription:"Scan Prescription", search:"Search",
    profile:"Profile", healthTools:"Health Tools", signOut:"Sign out",
    secure:"Secure medical document workspace", jwt:"● JWT secured",
    english:"English", hindi:"Hindi", marathi:"Marathi",
    healthToolsSub:"Expiry alerts, reminders, adherence, caregiver access, AI search and reports.",
    expiryAlerts:"Expiry Alerts", reminders:"Reminders", adherence:"Adherence",
    caregiver:"Caregiver", aiSearch:"AI Search", interaction:"Interaction Check", report:"Doctor Report",
    noAlerts:"No expired or near-expiry medicines detected.", add:"Add", delete:"Delete",
    reminderTitle:"Reminder title", dose:"Dose", refillDate:"Refill date", time:"Time",
    addCaregiver:"Add caregiver", caregiverName:"Caregiver name", remove:"Remove",
    logTaken:"Log taken today", logMissed:"Log missed today", searchPlaceholder:"Ask AI: show expired medicines, paracetamol, batch AB123…",
    ask:"Ask AI", searching:"Searching…", noResults:"No matching medicines found.",
    startSearch:"Ask a question or search your saved medicine records.",
    aiHint:"AI Search understands medicine names, composition, manufacturer, batch numbers, expiry and natural-language questions.",
    found:"Found", savedMedicines:"saved medicine(s)", expired:"expired", nearExpiry:"near expiry",
    valid:"valid", unknown:"unknown expiry", permission:"Permission", relationship:"Relationship",
    name:"Name", email:"Email", phone:"Phone", language:"Language", reportTitle:"MediScan AI — Medical document summary"
  },
  hi:{
    dashboard:"डैशबोर्ड", prescriptions:"प्रिस्क्रिप्शन", medicines:"दवाइयाँ",
    scanMedicine:"दवा स्कैन करें", scanPrescription:"प्रिस्क्रिप्शन स्कैन करें", search:"खोज",
    profile:"प्रोफ़ाइल", healthTools:"हेल्थ टूल्स", signOut:"साइन आउट",
    secure:"सुरक्षित मेडिकल डॉक्यूमेंट वर्कस्पेस", jwt:"● JWT सुरक्षित",
    english:"अंग्रेज़ी", hindi:"हिंदी", marathi:"मराठी",
    healthToolsSub:"एक्सपायरी अलर्ट, रिमाइंडर, adherence, caregiver access, AI search और रिपोर्ट।",
    expiryAlerts:"एक्सपायरी अलर्ट", reminders:"रिमाइंडर", adherence:"दवा पालन",
    caregiver:"केयरगिवर", aiSearch:"AI सर्च", interaction:"इंटरैक्शन चेक", report:"डॉक्टर रिपोर्ट",
    noAlerts:"कोई expired या जल्दी expire होने वाली दवा नहीं मिली।", add:"जोड़ें", delete:"हटाएँ",
    reminderTitle:"रिमाइंडर का नाम", dose:"डोज़", refillDate:"रीफिल तारीख", time:"समय",
    addCaregiver:"केयरगिवर जोड़ें", caregiverName:"केयरगिवर का नाम", remove:"हटाएँ",
    logTaken:"आज ली गई दवा लॉग करें", logMissed:"आज की छूटी दवा लॉग करें",
    searchPlaceholder:"AI से पूछें: expired दवाएँ दिखाओ, paracetamol, batch AB123…",
    ask:"AI से पूछें", searching:"खोज रहे हैं…", noResults:"कोई matching medicine नहीं मिली।",
    startSearch:"सहेजी गई दवाओं के बारे में सवाल पूछें या खोजें।",
    aiHint:"AI Search दवा नाम, composition, manufacturer, batch number, expiry और natural-language सवाल समझता है।",
    found:"मिलीं", savedMedicines:"सहेजी गई दवाएँ", expired:"expired", nearExpiry:"जल्द expire",
    valid:"valid", unknown:"expiry अज्ञात", permission:"अनुमति", relationship:"रिश्ता",
    name:"नाम", email:"ईमेल", phone:"फोन", language:"भाषा", reportTitle:"MediScan AI — मेडिकल डॉक्यूमेंट सारांश"
  },
  mr:{
    dashboard:"डॅशबोर्ड", prescriptions:"प्रिस्क्रिप्शन", medicines:"औषधे",
    scanMedicine:"औषध स्कॅन करा", scanPrescription:"प्रिस्क्रिप्शन स्कॅन करा", search:"शोध",
    profile:"प्रोफाइल", healthTools:"हेल्थ टूल्स", signOut:"साइन आउट",
    secure:"सुरक्षित मेडिकल डॉक्युमेंट वर्कस्पेस", jwt:"● JWT सुरक्षित",
    english:"इंग्रजी", hindi:"हिंदी", marathi:"मराठी",
    healthToolsSub:"Expiry alerts, reminders, adherence, caregiver access, AI search आणि reports.",
    expiryAlerts:"Expiry Alerts", reminders:"Reminders", adherence:"Adherence",
    caregiver:"Caregiver", aiSearch:"AI Search", interaction:"Interaction Check", report:"Doctor Report",
    noAlerts:"Expired किंवा लवकर expire होणारी औषधे आढळली नाहीत.", add:"जोडा", delete:"हटवा",
    reminderTitle:"Reminder title", dose:"Dose", refillDate:"Refill date", time:"वेळ",
    addCaregiver:"Caregiver जोडा", caregiverName:"Caregiver चे नाव", remove:"हटवा",
    logTaken:"आज घेतलेली औषध नोंदवा", logMissed:"आज चुकलेली औषध नोंदवा",
    searchPlaceholder:"AI ला विचारा: expired औषधे दाखवा, paracetamol, batch AB123…",
    ask:"AI ला विचारा", searching:"शोधत आहे…", noResults:"Matching औषध सापडले नाही.",
    startSearch:"साठवलेल्या औषधांबद्दल प्रश्न विचारा किंवा शोधा.",
    aiHint:"AI Search औषधाचे नाव, composition, manufacturer, batch number, expiry आणि natural-language प्रश्न समजतो.",
    found:"सापडली", savedMedicines:"साठवलेली औषधे", expired:"expired", nearExpiry:"लवकर expire",
    valid:"valid", unknown:"expiry अज्ञात", permission:"परवानगी", relationship:"नाते",
    name:"नाव", email:"ईमेल", phone:"फोन", language:"भाषा", reportTitle:"MediScan AI — मेडिकल डॉक्युमेंट सारांश"
  }
};

const LanguageContext=createContext(null);
export function LanguageProvider({children}){
  const [language,setLanguage]=useState(()=>localStorage.getItem("mediscan_language")||"en");
  useEffect(()=>localStorage.setItem("mediscan_language",language),[language]);
  const value=useMemo(()=>({language,setLanguage,t:(key)=>dictionaries[language]?.[key]??dictionaries.en[key]??key}),[language]);
  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>;
}
export function useLanguage(){return useContext(LanguageContext);}
