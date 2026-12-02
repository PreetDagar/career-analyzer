import { NavLink, Navigate, Outlet, Route, Routes } from "react-router-dom";
import { useAuth } from "./AuthContext.jsx";
import Auth from "./pages/Auth.jsx";
import Dashboard from "./pages/Dashboard.jsx";
import Resumes from "./pages/Resumes.jsx";
import Analyze from "./pages/Analyze.jsx";
import AnalysisDetail from "./pages/AnalysisDetail.jsx";
import CareerPaths from "./pages/CareerPaths.jsx";

function Shell() {
  const { user, loading, logout } = useAuth();
  if (loading) return <p className="center-note">Loading your account…</p>;
  if (!user) return <Navigate to="/login" replace />;

  return (
    <div className="shell">
      <header className="topbar">
        <span className="brand">Resume Analyzer</span>
        <nav>
          <NavLink to="/" end>Dashboard</NavLink>
          <NavLink to="/resumes">Resumes</NavLink>
          <NavLink to="/analyze">New analysis</NavLink>
          <NavLink to="/paths">Career paths</NavLink>
        </nav>
        <div className="who">
          <span>{user.full_name}</span>
          <button className="btn ghost" onClick={logout}>Log out</button>
        </div>
      </header>
      <main className="page">
        <Outlet />
      </main>
    </div>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Auth mode="login" />} />
      <Route path="/register" element={<Auth mode="register" />} />
      <Route element={<Shell />}>
        <Route index element={<Dashboard />} />
        <Route path="resumes" element={<Resumes />} />
        <Route path="analyze" element={<Analyze />} />
        <Route path="analyses/:id" element={<AnalysisDetail />} />
        <Route path="paths" element={<CareerPaths />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
