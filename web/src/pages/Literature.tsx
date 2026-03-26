import { useState } from "react";
import { api } from "../api/client";

type Item = {
  title: string;
  url: string;
  authors?: string | null;
  published?: string | null;
  venue?: string | null;
  source: string;
};

export default function Literature() {
  const [source, setSource] = useState<"pubmed" | "arxiv" | "semantic_scholar">("pubmed");
  const [q, setQ] = useState("");
  const [items, setItems] = useState<Item[]>([]);
  const [err, setErr] = useState("");
  const [feedLog, setFeedLog] = useState<string>("");

  async function search() {
    setErr("");
    try {
      const out = await api<{ items: Item[]; error: string | null }>("/literature/search", {
        method: "POST",
        body: JSON.stringify({ source, query: q, max_results: 10 }),
      });
      setItems(out.items);
      if (out.error) setErr(out.error);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "失败");
    }
  }

  async function refreshFeed() {
    setErr("");
    setFeedLog("");
    try {
      const out = await api<{ results: { source: string; error: string | null; items: Item[] }[] }>(
        "/literature/feed/refresh",
        {
          method: "POST",
          body: JSON.stringify({ sources: ["pubmed", "arxiv"] }),
        }
      );
      const lines: string[] = [];
      for (const r of out.results) {
        lines.push(`【${r.source}】${r.error ? r.error : `${r.items.length} 条`}`);
      }
      setFeedLog(lines.join("\n"));
      const merged = out.results.flatMap((r) => r.items);
      if (merged.length) setItems(merged);
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "刷新失败");
    }
  }

  return (
    <div className="stack">
      <h2 style={{ margin: 0 }}>文献（真实 API）</h2>
      <p style={{ color: "var(--muted)", margin: 0 }}>
        列表来自 PubMed / arXiv / Semantic Scholar，可点击链接核验。速递需先在设置里配英文关键词，并手动刷新。
      </p>
      <div className="card stack">
        <div className="row">
          <select value={source} onChange={(e) => setSource(e.target.value as typeof source)}>
            <option value="pubmed">PubMed</option>
            <option value="arxiv">arXiv</option>
            <option value="semantic_scholar">Semantic Scholar</option>
          </select>
          <input
            style={{ flex: 1 }}
            value={q}
            onChange={(e) => setQ(e.target.value)}
            placeholder="检索词（英文推荐）"
          />
          <button type="button" className="btn btn-primary" onClick={search}>
            检索
          </button>
        </div>
        <button type="button" className="btn" onClick={refreshFeed}>
          按关键词手动刷新速递（PubMed+arXiv）
        </button>
        {feedLog && (
          <pre style={{ fontSize: "0.85rem", color: "var(--muted)", whiteSpace: "pre-wrap" }}>
            {feedLog}
          </pre>
        )}
      </div>
      {err && <p className="error">{err}</p>}
      <div className="card stack">
        {items.map((it, i) => (
          <div key={i} className="lit-item">
            <a href={it.url} target="_blank" rel="noreferrer">
              {it.title}
            </a>
            <div style={{ fontSize: "0.85rem", color: "var(--muted)" }}>
              {it.source}
              {it.authors ? ` · ${it.authors}` : ""}
              {it.published ? ` · ${it.published}` : ""}
              {it.venue ? ` · ${it.venue}` : ""}
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}
