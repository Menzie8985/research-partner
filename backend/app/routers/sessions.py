from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import CurrentUser
from app.models import ChatSession, FileAsset, Message, Project
from app.schemas import ChatMessageIn, ChatMessageOut, MessageOut, SessionCreate, SessionOut, SessionPatch
from app.services.llm import chat_completion
from app.services.project_context import build_project_context_block

router = APIRouter(prefix="/sessions", tags=["sessions"])


@router.get("", response_model=list[SessionOut])
def list_sessions(user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    rows = (
        db.query(ChatSession)
        .filter(ChatSession.user_id == user.id)
        .order_by(ChatSession.updated_at.desc())
        .all()
    )
    return [SessionOut.model_validate(s) for s in rows]


@router.post("", response_model=SessionOut)
def create_session(body: SessionCreate, user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    pid = body.project_id
    if pid:
        p = db.get(Project, pid)
        if not p or p.user_id != user.id:
            raise HTTPException(status_code=404, detail="课题不存在")
    s = ChatSession(user_id=user.id, project_id=pid)
    db.add(s)
    db.commit()
    db.refresh(s)
    return SessionOut.model_validate(s)


@router.get("/{session_id}", response_model=SessionOut)
def get_session(session_id: str, user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    s = db.get(ChatSession, session_id)
    if not s or s.user_id != user.id:
        raise HTTPException(status_code=404, detail="会话不存在")
    return SessionOut.model_validate(s)


@router.patch("/{session_id}", response_model=SessionOut)
def patch_session(
    session_id: str,
    body: SessionPatch,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    s = db.get(ChatSession, session_id)
    if not s or s.user_id != user.id:
        raise HTTPException(status_code=404, detail="会话不存在")
    if body.title is not None:
        s.title = body.title.strip()
    if body.project_id is not None:
        if body.project_id:
            p = db.get(Project, body.project_id)
            if not p or p.user_id != user.id:
                raise HTTPException(status_code=404, detail="课题不存在")
        s.project_id = body.project_id or None
    db.commit()
    db.refresh(s)
    return SessionOut.model_validate(s)


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_session(session_id: str, user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    s = db.get(ChatSession, session_id)
    if not s or s.user_id != user.id:
        raise HTTPException(status_code=404, detail="会话不存在")
    db.delete(s)
    db.commit()
    return None


@router.get("/{session_id}/messages", response_model=list[MessageOut])
def list_messages(session_id: str, user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    s = db.get(ChatSession, session_id)
    if not s or s.user_id != user.id:
        raise HTTPException(status_code=404, detail="会话不存在")
    rows = (
        db.query(Message)
        .filter(Message.session_id == s.id)
        .order_by(Message.created_at.asc())
        .all()
    )
    return [MessageOut.model_validate(m) for m in rows]


@router.post("/{session_id}/messages", response_model=ChatMessageOut)
def send_message(
    session_id: str,
    body: ChatMessageIn,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    from datetime import datetime

    s = db.get(ChatSession, session_id)
    if not s or s.user_id != user.id:
        raise HTTPException(status_code=404, detail="会话不存在")

    attach_parts: list[str] = []
    for fid in body.attachment_file_ids[:5]:
        f = db.get(FileAsset, fid)
        if not f or f.user_id != user.id:
            raise HTTPException(status_code=400, detail=f"附件不存在或无权限：{fid}")
        ex = f.text_excerpt or "（未能提取正文，仅记录文件名）"
        attach_parts.append(f"- {f.original_name}（{f.mime_type}）\n  摘录：{ex}")

    attachment_summary = "\n".join(attach_parts) if attach_parts else None
    user_content = body.content.strip()
    if attach_parts:
        user_content += "\n\n【用户附件说明】\n" + "\n".join(attach_parts)

    user_msg = Message(
        session_id=s.id,
        role="user",
        content=body.content.strip(),
        attachment_summary=attachment_summary,
    )
    db.add(user_msg)
    db.flush()

    prior_user = (
        db.query(Message)
        .filter(Message.session_id == s.id, Message.role == "user", Message.id != user_msg.id)
        .count()
    )
    if s.title in ("新会话", "") and prior_user == 0:
        s.title = (body.content.strip()[:48] + "…") if len(body.content.strip()) > 48 else body.content.strip()

    ctx = build_project_context_block(db, s)
    history = (
        db.query(Message)
        .filter(Message.session_id == s.id, Message.id != user_msg.id)
        .order_by(Message.created_at.desc())
        .limit(24)
        .all()
    )
    history = list(reversed(history))

    llm_messages: list[dict[str, str]] = []
    for m in history:
        if m.role not in ("user", "assistant"):
            continue
        llm_messages.append({"role": m.role, "content": m.content})
    final_user = user_content
    if ctx:
        final_user = ctx + "\n\n---\n【用户本轮输入】\n" + user_content
    llm_messages.append({"role": "user", "content": final_user})

    assistant_text, err = chat_completion(llm_messages)
    if err:
        assistant_text = f"（模型暂时不可用）{err}"

    asst_msg = Message(
        session_id=s.id,
        role="assistant",
        content=assistant_text,
        attachment_summary=None,
    )
    db.add(asst_msg)
    s.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(user_msg)
    db.refresh(asst_msg)
    return ChatMessageOut(
        user_message=MessageOut.model_validate(user_msg),
        assistant_message=MessageOut.model_validate(asst_msg),
    )
