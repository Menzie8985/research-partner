import { Navigate, Outlet, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth/AuthContext";
import Layout from "./components/Layout";
import Chat from "./pages/Chat";
import Home from "./pages/Home";
import Literature from "./pages/Literature";
import Login from "./pages/Login";
import Privacy from "./pages/Privacy";
import ProjectDetail from "./pages/ProjectDetail";
import Projects from "./pages/Projects";
import Register from "./pages/Register";
import Settings from "./pages/Settings";
import Terms from "./pages/Terms";

function RequireAuth() {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="auth-page">
        <p>加载中…</p>
      </div>
    );
  }
  if (!user) return <Navigate to="/login" replace />;
  return <Outlet />;
}

export default function App() {
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/register" element={<Register />} />
      <Route path="/terms" element={<Terms />} />
      <Route path="/privacy" element={<Privacy />} />
      <Route element={<RequireAuth />}>
        <Route element={<Layout />}>
          <Route path="/" element={<Home />} />
          <Route path="/projects" element={<Projects />} />
          <Route path="/projects/:id" element={<ProjectDetail />} />
          <Route path="/session/:id" element={<Chat />} />
          <Route path="/settings" element={<Settings />} />
          <Route path="/literature" element={<Literature />} />
        </Route>
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
