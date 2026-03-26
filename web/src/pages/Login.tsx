import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, setToken } from "../api/client";
import { useAuth } from "../auth/AuthContext";

export default function Login() {
  const nav = useNavigate();
  const { refreshMe } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setErr("");
    try {
      const t = await api<{ access_token: string }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setToken(t.access_token);
      await refreshMe();
      nav("/");
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "登录失败");
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card card stack">
        <h1 className="brand">科研伙伴 Agent</h1>
        <p style={{ color: "var(--muted)", margin: 0 }}>登录以同步会话与课题</p>
        <form className="stack" onSubmit={submit}>
          <label>
            邮箱
            <input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required />
          </label>
          <label>
            密码
            <input
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              type="password"
              required
            />
          </label>
          {err && <p className="error">{err}</p>}
          <button className="btn btn-primary" type="submit">
            登录
          </button>
        </form>
        <p>
          还没有账号？<Link to="/register">注册</Link>
        </p>
        <p>
          <Link to="/terms">用户协议</Link> · <Link to="/privacy">隐私政策</Link>
        </p>
      </div>
    </div>
  );
}
