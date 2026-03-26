import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { api } from "../api/client";

type Project = {
  id: string;
  name: string;
  phase_label: string;
  updated_at: string;
};

export default function Projects() {
  const [list, setList] = useState<Project[]>([]);
  const [name, setName] = useState("");
  const [err, setErr] = useState("");

  async function load() {
    const rows = await api<Project[]>("/projects");
    setList(rows);
  }

  useEffect(() => {
    load().catch((e) => setErr(String(e)));
  }, []);

  async function create(e: React.FormEvent) {
    e.preventDefault();
    setErr("");
    try {
      await api("/projects", {
        method: "POST",
        body: JSON.stringify({ name: name.trim(), summary_note: "", phase_label: "进行中" }),
      });
      setName("");
      await load();
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "失败");
    }
  }

  return (
    <div className="stack">
      <h2 style={{ margin: 0 }}>课题</h2>
      <form className="card row" onSubmit={create} style={{ alignItems: "flex-end" }}>
        <label style={{ flex: 1 }}>
          新建课题名称
          <input value={name} onChange={(e) => setName(e.target.value)} required />
        </label>
        <button className="btn btn-primary" type="submit">
          创建
        </button>
      </form>
      {err && <p className="error">{err}</p>}
      <div className="card stack">
        {list.map((p) => (
          <Link key={p.id} to={`/projects/${p.id}`}>
            {p.name} <span style={{ color: "var(--muted)" }}>· {p.phase_label}</span>
          </Link>
        ))}
      </div>
    </div>
  );
}
