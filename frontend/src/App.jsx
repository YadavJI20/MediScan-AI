import { useEffect, useState } from "react";
import { Navigate, NavLink, Route, Routes, useLocation, useNavigate } from "react-router-dom";
import { api, clearToken, getToken } from "./services/api";
import Dashboard from "./pages/Dashboard";
import Documents from "./pages/Documents";
import DocumentDetails from "./pages/DocumentDetails";
import Login from "./pages/Login";
import Register from "./pages/Register";
import Medicines from "./pages/Medicines";
import MedicineScanner from "./pages/MedicineScanner";
import PrescriptionScanner from "./pages/PrescriptionScanner";
import Profile from "./pages/Profile";
import Search from "./pages/Search";
import MedicineDetails from "./pages/MedicineDetails";
import HealthTools from "./pages/HealthTools";
import "./App.css";
import {LanguageProvider,useLanguage} from "./LanguageContext";

function ProtectedLayout({ user, onLogout }) {
  const location = useLocation();
  const navigate = useNavigate();
  const {t,language,setLanguage}=useLanguage();
  const nav = [
    ["/", "⌂", t("dashboard")],
    ["/prescriptions", "▤", t("prescriptions")],
    ["/medicines", "▦", t("medicines")],
    ["/scan/medicine", "◎", t("scanMedicine")],
    ["/scan/prescription", "▧", t("scanPrescription")],
    ["/search", "⌕", t("search")],
    ["/profile", "◉", t("profile")],
    ["/tools", "⚙", t("healthTools")],
  ];
  const title = location.pathname === "/" ? "Dashboard" : nav.find(([path]) => location.pathname.startsWith(path) && path !== "/")?.[2] || "MediScan AI";

  const logout = () => { clearToken(); onLogout(); navigate("/login", { replace: true }); };

  return <div className="app-shell">
    <aside className="sidebar">
      <div className="logo"><span>✚</span><strong>MediScan</strong><em>AI</em></div>
      <nav className="sidebar-nav">{nav.map(([path, icon, label]) => <NavLink key={path} to={path} end={path === "/"} className={({isActive}) => `nav-link ${isActive ? "active" : ""}`}><span>{icon}</span>{label}</NavLink>)}</nav>
      <div className="sidebar-bottom">
        <div className="mini-user"><div className="avatar">{user?.name?.charAt(0)?.toUpperCase() || "U"}</div><div><b>{user?.name || "User"}</b><small>{user?.email || ""}</small></div></div>
        <button className="nav-link logout" onClick={logout}><span>↪</span>Sign out</button>
      </div>
    </aside>
    <main className="main-content">
      <header className="topbar"><div><h1>{title}</h1><p>{t("secure")}</p></div><div className="topbar-actions"><select className="language-select" value={language} onChange={e=>setLanguage(e.target.value)} aria-label={t("language")}><option value="en">🇬🇧 {t("english")}</option><option value="hi">🇮🇳 {t("hindi")}</option><option value="mr">🇮🇳 {t("marathi")}</option></select><div className="secure-badge">{t("jwt")}</div></div></header>
      <div className="page-content"><Routes>
        <Route path="/" element={<Dashboard user={user} />} />
        <Route path="/prescriptions" element={<Documents />} />
        <Route path="/prescriptions/:id" element={<DocumentDetails />} />
        <Route path="/medicines" element={<Medicines />} />
        <Route path="/medicines/:id" element={<MedicineDetails />} />
        <Route path="/tools" element={<HealthTools />} />
        <Route path="/tools/expiry" element={<HealthTools defaultTab="alerts" />} />
        <Route path="/tools/reminders" element={<HealthTools defaultTab="reminders" />} />
        <Route path="/tools/adherence" element={<HealthTools defaultTab="adherence" />} />
        <Route path="/tools/caregiver" element={<HealthTools defaultTab="caregiver" />} />
        <Route path="/tools/ai-search" element={<HealthTools defaultTab="assistant" />} />
        <Route path="/tools/interaction" element={<HealthTools defaultTab="interaction" />} />
        <Route path="/tools/report" element={<HealthTools defaultTab="report" />} />
        <Route path="/scan/medicine" element={<MedicineScanner />} />
        <Route path="/scan/prescription" element={<PrescriptionScanner />} />
        <Route path="/search" element={<Search />} />
        <Route path="/profile" element={<Profile user={user} />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes></div>
    </main>
  </div>;
}

export default function App() {
  const [user, setUser] = useState(null);
  const [checking, setChecking] = useState(Boolean(getToken()));

  useEffect(() => {
    const unauthorized = () => setUser(null);
    window.addEventListener("mediscan:unauthorized", unauthorized);
    if (getToken()) api.profile().then((r) => setUser(r.user)).catch(() => clearToken()).finally(() => setChecking(false));
    else setChecking(false);
    return () => window.removeEventListener("mediscan:unauthorized", unauthorized);
  }, []);

  if (checking) return <div className="screen-center"><div className="spinner"/><p>Checking secure session…</p></div>;

  return <LanguageProvider><Routes>
    <Route path="/login" element={user ? <Navigate to="/" replace /> : <Login onLogin={setUser} />} />
    <Route path="/register" element={user ? <Navigate to="/" replace /> : <Register />} />
    <Route path="/*" element={user ? <ProtectedLayout user={user} onLogout={() => setUser(null)} /> : <Navigate to="/login" replace />} />
  </Routes></LanguageProvider>;
}
