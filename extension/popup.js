const baseEl = document.getElementById("base");
const tokenEl = document.getElementById("token");
const outEl = document.getElementById("out");

function log(s) {
  outEl.textContent = typeof s === "string" ? s : JSON.stringify(s, null, 2);
}

chrome.storage.local.get(["rp_api_base", "rp_token_ext"], (r) => {
  if (r.rp_api_base) baseEl.value = r.rp_api_base;
  if (r.rp_token_ext) tokenEl.value = r.rp_token_ext;
});

document.getElementById("save").onclick = () => {
  chrome.storage.local.set({
    rp_api_base: baseEl.value.trim(),
    rp_token_ext: tokenEl.value.trim(),
  });
  log("已保存");
};

document.getElementById("openWeb").onclick = () => {
  chrome.tabs.create({ url: "http://127.0.0.1:5173/" });
};

document.getElementById("ctx").onclick = async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  if (!tab?.id) return log("无活动标签页");
  log(`标题：${tab.title || ""}\n链接：${tab.url || ""}\n\n可复制到 Web 会话中作为上下文。`);
};

document.getElementById("sessions").onclick = async () => {
  const base = baseEl.value.replace(/\/$/, "");
  const token = tokenEl.value.trim();
  if (!token) return log("请先填写 Token");
  try {
    const r = await fetch(`${base}/api/sessions`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    const j = await r.json();
    if (!r.ok) return log(j.detail || j);
    log(j);
  } catch (e) {
    log(String(e));
  }
};
