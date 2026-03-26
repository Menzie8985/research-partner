import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api/client";

type Task = {
  id: string;
  title: string;
  task_type: string;
  due_date: string | null;
  completed_at: string | null;
};

type Detail = {
  id: string;
  name: string;
  summary_note: string;
  phase_label: string;
  milestones: string[];
  feed_keywords_override: string[] | null;
  tasks: Task[];
};

export default function ProjectDetail() {
  const { id } = useParams<{ id: string }>();
  const [p, setP] = useState<Detail | null>(null);
  const [name, setName] = useState("");
  const [taskTitle, setTaskTitle] = useState("");
  const [taskType, setTaskType] = useState<"deadline" | "habit">("deadline");
  const [err, setErr] = useState("");

  async function load() {
    if (!id) return;
    const d = await api<Detail>(`/projects/${id}`);
    setP(d);
    setName(d.name);
  }

  useEffect(() => {
    load().catch((e) => setErr(String(e)));
  }, [id]);

  async function saveName() {
    if (!id) return;
    setErr("");
    try {
      await api(`/projects/${id}`, {
        method: "PATCH",
        body: JSON.stringify({ name: name.trim() }),
      });
      await load();
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "失败");
    }
  }

  async function addTask(e: React.FormEvent) {
    e.preventDefault();
    if (!id) return;
    await api(`/projects/${id}/tasks`, {
      method: "POST",
      body: JSON.stringify({ title: taskTitle.trim(), task_type: taskType }),
    });
    setTaskTitle("");
    await load();
  }

  async function toggleTask(tid: string, completed: boolean) {
    await api(`/projects/tasks/${tid}`, {
      method: "PATCH",
      body: JSON.stringify({ completed }),
    });
    await load();
  }

  if (!p) return <p>加载中…</p>;

  return (
    <div className="stack">
      <h2 style={{ margin: 0 }}>课题详情</h2>
      <div className="card stack">
        <label>
          课题名称（改名不影响会话绑定）
          <div className="row">
            <input value={name} onChange={(e) => setName(e.target.value)} />
            <button type="button" className="btn btn-primary" onClick={saveName}>
              保存名称
            </button>
          </div>
        </label>
        <p style={{ color: "var(--muted)", margin: 0 }}>
          阶段：{p.phase_label} · 任务数 {p.tasks.length}
        </p>
      </div>
      {err && <p className="error">{err}</p>}
      <h3>任务</h3>
      <form className="card row" onSubmit={addTask}>
        <input
          placeholder="任务标题"
          value={taskTitle}
          onChange={(e) => setTaskTitle(e.target.value)}
          required
          style={{ flex: 1 }}
        />
        <select value={taskType} onChange={(e) => setTaskType(e.target.value as "deadline" | "habit")}>
          <option value="deadline">截止型</option>
          <option value="habit">习惯型</option>
        </select>
        <button className="btn btn-primary" type="submit">
          添加
        </button>
      </form>
      <div className="card stack">
        {p.tasks.map((t) => (
          <label key={t.id} className="row" style={{ gap: "0.75rem" }}>
            <input
              type="checkbox"
              checked={!!t.completed_at}
              onChange={(e) => toggleTask(t.id, e.target.checked)}
            />
            <span>
              [{t.task_type}] {t.title}
            </span>
          </label>
        ))}
      </div>
    </div>
  );
}
