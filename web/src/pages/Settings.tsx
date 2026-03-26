import { useEffect, useState } from "react";
import { api } from "../api/client";
import { useAuth } from "../auth/AuthContext";

export default function Settings() {
  const { user, refreshMe } = useAuth();
  const [theme, setTheme] = useState<"academic" | "companion">("academic");
  const [gmode, setGmode] = useState<"off" | "streak_only" | "light_partner">("off");
  const [kws, setKws] = useState("");
  const [maxR, setMaxR] = useState(8);
  const [msg, setMsg] = useState("");

  useEffect(() => {
    if (!user) return;
    setTheme(user.preferences.ui_theme);
    setGmode(user.preferences.gamification_mode);
    setKws(user.preferences.feed_keywords.join(", "));
    setMaxR(user.preferences.feed_max_results);
  }, [user]);

  async function save() {
    setMsg("");
    const arr = kws
      .split(/[,，\n]/)
      .map((s) => s.trim())
      .filter(Boolean);
    await api("/me/preferences", {
      method: "PATCH",
      body: JSON.stringify({
        ui_theme: theme,
        gamification_mode: gmode,
        feed_keywords: arr,
        feed_max_results: maxR,
      }),
    });
    document.documentElement.dataset.ui = theme;
    await refreshMe();
    setMsg("已保存");
  }

  return (
    <div className="stack">
      <h2 style={{ margin: 0 }}>外观与激励</h2>
      <div className="card stack">
        <label>
          视觉主题
          <select value={theme} onChange={(e) => setTheme(e.target.value as "academic" | "companion")}>
            <option value="academic">学术简洁</option>
            <option value="companion">轻松陪伴</option>
          </select>
        </label>
        <label>
          激励模式（可一键关闭）
          <select
            value={gmode}
            onChange={(e) =>
              setGmode(e.target.value as "off" | "streak_only" | "light_partner")
            }
          >
            <option value="off">关闭（不展示 XP 等）</option>
            <option value="streak_only">仅连续记录</option>
            <option value="light_partner">轻量伙伴（XP / 等级）</option>
          </select>
        </label>
        <label>
          文献速递关键词（英文，逗号分隔）
          <input value={kws} onChange={(e) => setKws(e.target.value)} placeholder="e.g. EEG, representational similarity" />
        </label>
        <label>
          每次刷新最多条数
          <input
            type="number"
            min={1}
            max={30}
            value={maxR}
            onChange={(e) => setMaxR(Number(e.target.value))}
          />
        </label>
        <button type="button" className="btn btn-primary" onClick={save}>
          保存设置
        </button>
        {msg && <p style={{ color: "var(--muted)" }}>{msg}</p>}
      </div>
    </div>
  );
}
