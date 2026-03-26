# 路线 B：公网作品集部署（后端 Render + 前端 Vercel）

按顺序做即可。默认假设 **Git 仓库根目录就是 `research-partner` 文件夹**（内含 `backend/`、`web/`）。若你把上一级整个 `Documents` 当仓库，请在 Render 里把 **Root Directory** 改成 `research-partner/backend`。

---

## 第 0 步：准备 GitHub 仓库

1. 在 GitHub 新建空仓库（不要勾选自动添加 README，避免冲突）。
2. 在本地 `research-partner` 目录执行（替换成你的仓库地址）：

```bash
cd /path/to/research-partner
git init
git add .
git commit -m "chore: initial research-partner"
git remote add origin https://github.com/你的用户名/你的仓库名.git
git branch -M main
git push -u origin main
```

3. **确认 `.gitignore` 已忽略** `backend/.env`、`backend/data/`、`.venv`，**永远不要**把真实 API Key 推上去。

---

## 第 1 步：部署后端（Render）

1. 打开 [https://render.com](https://render.com) ，注册/登录（可用 GitHub）。
2. **Dashboard → New + → Web Service**，连接你的 GitHub 仓库。
3. 配置建议：
   - **Name**：例如 `research-partner-api`
   - **Region**：离用户近即可
   - **Branch**：`main`
   - **Root Directory**：`backend`
   - **Runtime**：Python 3
   - **Build Command**：`pip install -r requirements.txt`
   - **Start Command**：`uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - **Instance type**：Free（免费冷启动较慢，属正常）

4. 或使用本仓库根目录的 **`render.yaml`**：**New → Blueprint**，选中仓库后按向导创建（仍需在控制台补全下面环境变量）。

5. 在 **Environment** 里添加变量（**同步保存**）：

| Key | 说明 |
|-----|------|
| `OPENAI_API_KEY` | 你的模型 Key（如 DeepSeek） |
| `OPENAI_BASE_URL` | 如 `https://api.deepseek.com/v1` |
| `OPENAI_MODEL` | 如 `deepseek-chat` |
| `JWT_SECRET` | 长随机串（可用 `openssl rand -hex 32` 生成） |
| `CORS_ORIGINS` | **先填占位** `https://placeholder.local`，部署完前端后再改成真实前端 URL（见第 3 步） |

可选（需代理访问外网时）：

| Key | 说明 |
|-----|------|
| `HTTP_PROXY` | `http://host:port` |
| `HTTPS_PROXY` | 同上 |

6. 点击 **Create Web Service**，等待首次构建完成。记下 **公网 URL**，例如：  
   `https://research-partner-api.onrender.com`

7. 浏览器访问：`https://你的后端域名/api/health` ，应看到 `{"status":"ok"}`。

### 关于 SQLite（重要）

免费 Web Service 的磁盘多为**临时的**：**重新部署或休眠恢复后，用户数据可能清空**。作品集演示可接受；若要持久化，后续可换 **Render Disk** 或 **PostgreSQL**（需改代码与 `DATABASE_URL`）。

---

## 第 2 步：部署前端（Vercel）

1. 打开 [https://vercel.com](https://vercel.com) ，用 GitHub 登录。
2. **Add New → Project**，导入同一仓库。
3. 配置：
   - **Framework Preset**：Vite（自动识别即可）
   - **Root Directory**：改为 **`web`**（点击 Edit）
   - **Build Command**：`npm run build`（默认即可）
   - **Output Directory**：`dist`

4. 在 **Environment Variables** 增加：

| Name | Value |
|------|--------|
| `VITE_API_BASE_URL` | **仅填后端根地址**，不要 `/api`，不要末尾 `/` 。例：`https://research-partner-api.onrender.com` |

5. **Deploy**。部署完成后得到前端地址，例如：  
   `https://research-partner.vercel.app`

6. 打开该地址，应能进入登录页；若接口跨域失败，继续第 3 步。

### 使用 Netlify 代替 Vercel

- 新建站点，连接仓库，**Base directory** 填 `web`。
- Build：`npm run build`，Publish directory：`dist`。
- 环境变量同样添加 `VITE_API_BASE_URL`。
- 可使用 `web/netlify.toml` 中的 SPA 重定向规则。

---

## 第 3 步：把前端域名写进后端 CORS

1. 回到 **Render** → 你的 Web Service → **Environment**。
2. 将 `CORS_ORIGINS` 改为你的**前端完整 origin**（无路径）：
   - 示例：`https://research-partner.vercel.app`
   - 若 Vercel 同时有 `*.vercel.app` 预览域名且也要测，可用英文逗号分隔多个：
     `https://research-partner.vercel.app,https://research-partner-xxx.vercel.app`
3. **Save**，等待服务自动重新部署。

---

## 第 4 步：验收

1. 用浏览器**隐私模式**打开前端 URL，**注册**新账号（生产库是新的）。
2. 登录 → 新建会话 → 发一条消息，确认模型正常。
3. 文献检索、上传等可按需自测。

---

## 故障排查

| 现象 | 处理 |
|------|------|
| 浏览器控制台 CORS 报错 | 检查 `CORS_ORIGINS` 是否与浏览器地址栏 origin **完全一致**（含 `https`、无尾斜杠） |
| 前端请求打到错误域名 | 在 Vercel **Redeploy**（改 env 后需重新构建），确认 `VITE_API_BASE_URL` 为后端根 URL |
| Render 构建失败 | 查看 Build Logs；确认 Root Directory 为 `backend` 且 `requirements.txt` 无冲突 |
| 502 / 应用崩溃 | 查看 Render Logs；常见为缺环境变量或 `PORT`（Render 会自动注入，勿写死 8000） |

---

## 环境变量一览（便于复制）

**Render（后端）**

```env
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.deepseek.com/v1
OPENAI_MODEL=deepseek-chat
JWT_SECRET=
CORS_ORIGINS=https://你的前端.vercel.app
```

**Vercel（前端 Build）**

```env
VITE_API_BASE_URL=https://你的后端.onrender.com
```

完成后，把 **前端 URL** 写进简历/作品集即可。
