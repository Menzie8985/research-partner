import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api } from "../api/client";

type Session = {
  id: string;
  title: string;
  project_id: string | null;
  updated_at: string;
};

export default function Home() {
  const nav = useNavigate();
  const [sessions, setSessions] = useState<Session[]>([]);
  const [err, setErr] = useState("");

  async function load() {
    try {
      const rows = await api<Session[]>("/sessions");
      setSessions(rows);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "加载失败");
    }
  }

  useEffect(() => {
    load();
  }, []);

  async function createSession() {
    try {
      const s = await api<Session>("/sessions", { method: "POST", body: "{}" });
      nav(`/session/${s.id}`);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "创建失败");
    }
  }

  return (
    <div className="stack">
      <div className="row" style={{ justifyContent: "space-between" }}>
        <h2 style={{ margin: 0 }}>会话</h2>
        <button type="button" className="btn btn-primary" onClick={createSession}>
          新建会话
        </button>
      </div>
      {err && <p className="error">{err}</p>}
      <div className="card stack">
        {sessions.length === 0 && <p style={{ color: "var(--muted)" }}>暂无会话，点击新建开始。</p>}
        {sessions.map((s) => (
          <div key={s.id} className="row" style={{ justifyContent: "space-between" }}>
            <Link to={`/session/${s.id}`}>{s.title}</Link>
            <span style={{ color: "var(--muted)", fontSize: "0.85rem" }}>
              {s.project_id ? "已绑定课题" : ""}
            </span>
          </div>
        ))}
      </div>
    </div>
  );
}
