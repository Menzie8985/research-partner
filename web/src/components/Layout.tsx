import { NavLink, Outlet } from "react-router-dom";
import { useAuth } from "../auth/AuthContext";

export default function Layout() {
  const { user, logout } = useAuth();
  const g = user?.preferences.gamification;

  return (
    <div className="shell">
      <aside className="side">
        <div className="brand" style={{ fontSize: "1.1rem", marginBottom: "0.5rem" }}>
          科研伙伴
        </div>
        <NavLink to="/" end>
          会话
        </NavLink>
        <NavLink to="/projects">课题</NavLink>
        <NavLink to="/literature">文献</NavLink>
        <NavLink to="/settings">设置</NavLink>
        <NavLink to="/terms">协议</NavLink>
        <NavLink to="/privacy">隐私</NavLink>
        <div style={{ marginTop: "auto", paddingTop: "1rem" }}>
          <div style={{ fontSize: "0.8rem", color: "var(--muted)" }}>{user?.email}</div>
          <button type="button" className="btn" style={{ marginTop: "0.35rem" }} onClick={logout}>
            退出
          </button>
        </div>
      </aside>
      <div>
        <header
          className="row"
          style={{
            padding: "0.75rem 1.5rem",
            borderBottom: "1px solid var(--border)",
            background: "var(--surface)",
            justifyContent: "space-between",
          }}
        >
          <span style={{ color: "var(--muted)", fontSize: "0.9rem" }}>
            不替代导师终审与合规审查
          </span>
          {g?.visible && (
            <div className="row">
              {g.habit_streak_days != null && (
                <span className="xp-pill">连续 {g.habit_streak_days} 天</span>
              )}
              {g.xp != null && g.level != null && (
                <span className="xp-pill">
                  Lv.{g.level} · {g.xp} XP
                </span>
              )}
            </div>
          )}
        </header>
        <main className="main-area">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
