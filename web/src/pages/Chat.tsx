import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api, uploadFile } from "../api/client";

type Message = {
  id: string;
  role: string;
  content: string;
  attachment_summary: string | null;
  created_at: string;
};

type Project = { id: string; name: string };

export default function Chat() {
  const { id } = useParams<{ id: string }>();
  const [messages, setMessages] = useState<Message[]>([]);
  const [projects, setProjects] = useState<Project[]>([]);
  const [projectId, setProjectId] = useState<string>("");
  const [input, setInput] = useState("");
  const [pendingFiles, setPendingFiles] = useState<string[]>([]);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");

  async function load() {
    if (!id) return;
    const [msgs, sess, plist] = await Promise.all([
      api<Message[]>(`/sessions/${id}/messages`),
      api<{ project_id: string | null }>(`/sessions/${id}`),
      api<Project[]>("/projects"),
    ]);
    setMessages(msgs);
    setProjects(plist);
    setProjectId(sess.project_id || "");
  }

  useEffect(() => {
    load().catch((e) => setErr(String(e)));
  }, [id]);

  async function bindProject() {
    if (!id) return;
    await api(`/sessions/${id}`, {
      method: "PATCH",
      body: JSON.stringify({ project_id: projectId || null }),
    });
    await load();
  }

  async function onPickFile(e: React.ChangeEvent<HTMLInputElement>) {
    const f = e.target.files?.[0];
    e.target.value = "";
    if (!f) return;
    setErr("");
    try {
      const up = await uploadFile(f);
      setPendingFiles((prev) => [...prev, up.id]);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "上传失败");
    }
  }

  async function send(e: React.FormEvent) {
    e.preventDefault();
    if (!id || !input.trim()) return;
    setBusy(true);
    setErr("");
    try {
      const res = await api<{ user_message: Message; assistant_message: Message }>(
        `/sessions/${id}/messages`,
        {
          method: "POST",
          body: JSON.stringify({ content: input.trim(), attachment_file_ids: pendingFiles }),
        }
      );
      setMessages((m) => [...m, res.user_message, res.assistant_message]);
      setInput("");
      setPendingFiles([]);
      await load();
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "发送失败");
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="stack">
      <h2 style={{ margin: 0 }}>对话</h2>
      <div className="card row" style={{ alignItems: "center" }}>
        <label className="row" style={{ flex: 1, alignItems: "center" }}>
          绑定课题
          <select
            value={projectId}
            onChange={(e) => setProjectId(e.target.value)}
            style={{ maxWidth: 220 }}
          >
            <option value="">（不绑定）</option>
            {projects.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </label>
        <button type="button" className="btn" onClick={bindProject}>
          保存绑定
        </button>
      </div>
      {err && <p className="error">{err}</p>}
      <div className="card stack" style={{ minHeight: 280 }}>
        {messages.map((m) => (
          <div key={m.id} className={m.role === "user" ? "msg-user" : "msg-asst"}>
            {m.content}
          </div>
        ))}
      </div>
      {pendingFiles.length > 0 && (
        <p style={{ fontSize: "0.9rem", color: "var(--muted)" }}>
          待发送附件 ID：{pendingFiles.join(", ")}
        </p>
      )}
      <form className="stack" onSubmit={send}>
        <textarea value={input} onChange={(e) => setInput(e.target.value)} placeholder="输入消息…" />
        <div className="row">
          <label className="btn">
            上传文件
            <input type="file" hidden onChange={onPickFile} />
          </label>
          <button className="btn btn-primary" type="submit" disabled={busy}>
            {busy ? "思考中…" : "发送"}
          </button>
        </div>
      </form>
    </div>
  );
}
