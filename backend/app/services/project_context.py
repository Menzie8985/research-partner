from __future__ import annotations

import json

from sqlalchemy.orm import Session

from app.models import ChatSession, Project, Task


def build_project_context_block(db: Session, session: ChatSession) -> str:
    if not session.project_id:
        return ""
    proj = db.get(Project, session.project_id)
    if not proj or proj.user_id != session.user_id:
        return ""
    try:
        milestones = json.loads(proj.milestones_json or "[]")
        if not isinstance(milestones, list):
            milestones = []
    except json.JSONDecodeError:
        milestones = []
    tasks = (
        db.query(Task)
        .filter(Task.project_id == proj.id)
        .order_by(Task.created_at.asc())
        .all()
    )
    lines = [
        "## 当前会话绑定的课题（结构化摘要，供你回答时参考）",
        f"- 课题名称：{proj.name}",
        f"- 阶段：{proj.phase_label or '未填写'}",
    ]
    if proj.summary_note.strip():
        lines.append(f"- 摘要说明：{proj.summary_note.strip()}")
    if milestones:
        lines.append("- 里程碑：" + "；".join(str(m) for m in milestones[:12]))
    if tasks:
        lines.append("- 任务列表：")
        for t in tasks[:40]:
            status = "已完成" if t.completed_at else "未完成"
            due = f"，截止 {t.due_date}" if t.due_date else ""
            lines.append(
                f"  - [{t.task_type}] {t.title} — {status}{due}"
            )
    lines.append("")
    return "\n".join(lines)
