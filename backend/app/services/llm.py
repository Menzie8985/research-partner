from __future__ import annotations

import httpx

from app.config import settings


def _friendly_llm_error(exc: Exception) -> str:
    base = settings.openai_base_url.rstrip("/")
    if isinstance(exc, httpx.ConnectError):
        return (
            "无法连接到模型服务（连接被拒绝或网络不可达）。\n"
            f"当前 OPENAI_BASE_URL={base}\n"
            "请检查：① URL 是否拼写正确、协议是否为 https；"
            "② 若指向本机（如 Ollama、本地网关），对应进程是否已启动、端口是否一致；"
            "③ 服务器访问外网 API 是否需要代理/VPN（本应用未自动走系统代理时，需在可联网环境部署）。\n"
            f"原始错误：{exc!s}"
        )
    if isinstance(exc, httpx.TimeoutException):
        return f"调用模型超时，请稍后重试或检查网络。当前 BASE_URL={base}"
    return f"调用模型失败：{exc!s}"

SYSTEM_PROMPT = """你是「科研伙伴 Agent」，面向研究生与科研工作者。请用中文为主回答，必要时中英术语并列。
风格要求：专业、清晰、可操作；步骤尽量具体，避免空泛鼓励。
涉及文献时：必须先基于用户或系统提供的检索结果中的条目作答，不得编造不存在的论文或链接；若无检索结果，应明确说明并给出可执行的检索建议（数据库与关键词），而不是虚构文献列表。
你不替代导师终审、伦理（IRB）或投稿合规审查；遇到此类边界请提醒用户咨询正式渠道。
"""


def chat_completion(messages: list[dict[str, str]]) -> tuple[str, str | None]:
    if not settings.openai_api_key:
        return "", "服务端未配置 OPENAI_API_KEY，请在部署环境中设置。"
    url = settings.openai_base_url.rstrip("/") + "/chat/completions"
    try:
        # trust_env=True：尊重环境变量 HTTP_PROXY / HTTPS_PROXY / ALL_PROXY，便于本机翻墙代理访问官方 API
        with httpx.Client(timeout=120.0, trust_env=True) as client:
            r = client.post(
                url,
                headers={
                    "Authorization": f"Bearer {settings.openai_api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": settings.openai_model,
                    "messages": [{"role": "system", "content": SYSTEM_PROMPT}, *messages],
                    "temperature": 0.5,
                },
            )
            if r.status_code >= 400:
                return "", f"模型接口错误 {r.status_code}: {r.text[:500]}"
            data = r.json()
            choice = (data.get("choices") or [{}])[0]
            msg = choice.get("message") or {}
            content = msg.get("content") or ""
            return content, None
    except (httpx.ConnectError, httpx.TimeoutException) as e:
        return "", _friendly_llm_error(e)
    except Exception as e:
        return "", _friendly_llm_error(e)
