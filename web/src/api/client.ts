const TOKEN_KEY = "rp_token";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(t: string | null) {
  if (t) localStorage.setItem(TOKEN_KEY, t);
  else localStorage.removeItem(TOKEN_KEY);
}

/** 从 FastAPI / 代理返回的正文中提取可读错误信息（只读一次 body） */
function errorMessageFromBody(text: string, statusText: string): string {
  const trimmed = text.trim();
  if (!trimmed) return statusText || "请求失败";
  try {
    const j = JSON.parse(trimmed) as { detail?: unknown };
    if (j.detail == null) return trimmed;
    if (typeof j.detail === "string") return j.detail;
    if (Array.isArray(j.detail)) {
      return j.detail
        .map((item: { msg?: string }) => (typeof item?.msg === "string" ? item.msg : JSON.stringify(item)))
        .join("；");
    }
    return JSON.stringify(j.detail);
  } catch {
    return trimmed;
  }
}

export async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const base = import.meta.env.VITE_API_BASE_URL as string | undefined;
  const url = (base ? `${base.replace(/\/$/, "")}/api` : "/api") + path;
  const headers: Record<string, string> = {
    ...(init?.headers as Record<string, string>),
  };
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  if (init?.body && !headers["Content-Type"]) headers["Content-Type"] = "application/json";
  const r = await fetch(url, { ...init, headers });
  const text = await r.text();

  if (!r.ok) {
    throw new Error(errorMessageFromBody(text, r.statusText));
  }
  if (r.status === 204 || text === "") return undefined as T;
  try {
    return JSON.parse(text) as T;
  } catch {
    throw new Error("服务器返回了非 JSON 响应");
  }
}

export async function uploadFile(file: File): Promise<{
  id: string;
  original_name: string;
  size_bytes: number;
  text_excerpt: string | null;
  mime_type: string;
}> {
  const base = import.meta.env.VITE_API_BASE_URL as string | undefined;
  const url = (base ? `${base.replace(/\/$/, "")}/api` : "/api") + "/uploads";
  const fd = new FormData();
  fd.append("file", file);
  const headers: Record<string, string> = {};
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  const r = await fetch(url, { method: "POST", headers, body: fd });
  const text = await r.text();
  if (!r.ok) {
    throw new Error(errorMessageFromBody(text, r.statusText));
  }
  try {
    return JSON.parse(text) as {
      id: string;
      original_name: string;
      size_bytes: number;
      text_excerpt: string | null;
      mime_type: string;
    };
  } catch {
    throw new Error("上传响应解析失败");
  }
}
