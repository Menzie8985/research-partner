import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { api, setToken } from "../api/client";
import { useAuth } from "../auth/AuthContext";

export default function Register() {
  const nav = useNavigate();
  const { refreshMe } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setErr("");
    try {
      const t = await api<{ access_token: string }>("/auth/register", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setToken(t.access_token);
      await refreshMe();
      nav("/");
    } catch (e: unknown) {
      setErr(e instanceof Error ? e.message : "注册失败");
    }
  }

  return (
    <div className="auth-page">
      <div className="auth-card card stack">
        <h1 className="brand">注册</h1>
        <form className="stack" onSubmit={submit}>
          <label>
            邮箱
            <input value={email} onChange={(e) => setEmail(e.target.value)} type="email" required />
          </label>
          <label>
            密码（至少 8 位）
            <input
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              type="password"
              minLength={8}
              required
            />
          </label>
          {err && <p className="error">{err}</p>}
          <button className="btn btn-primary" type="submit">
            注册并登录
          </button>
        </form>
        <p>
          已有账号？<Link to="/login">登录</Link>
        </p>
      </div>
    </div>
  );
}
