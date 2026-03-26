from __future__ import annotations

import json
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import CurrentUser
from app.models import Project, Task
from app.schemas import ProjectCreate, ProjectDetailOut, ProjectOut, ProjectPatch, TaskCreate, TaskOut, TaskPatch
from app.services.gamification import apply_habit_completion_reward, clear_xp_claim_on_reopen

router = APIRouter(prefix="/projects", tags=["projects"])


def _milestones_list(raw: str) -> list[str]:
    try:
        m = json.loads(raw or "[]")
        return [str(x) for x in m] if isinstance(m, list) else []
    except json.JSONDecodeError:
        return []


def _override_list(raw: Optional[str]) -> Optional[List[str]]:
    if raw is None:
        return None
    try:
        m = json.loads(raw)
        return [str(x) for x in m] if isinstance(m, list) else None
    except json.JSONDecodeError:
        return None


def project_to_out(p: Project) -> ProjectOut:
    return ProjectOut(
        id=p.id,
        name=p.name,
        summary_note=p.summary_note,
        phase_label=p.phase_label,
        milestones=_milestones_list(p.milestones_json),
        feed_keywords_override=_override_list(p.feed_keywords_override),
        created_at=p.created_at,
        updated_at=p.updated_at,
    )


@router.get("", response_model=list[ProjectOut])
def list_projects(user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    rows = db.query(Project).filter(Project.user_id == user.id).order_by(Project.updated_at.desc()).all()
    return [project_to_out(p) for p in rows]


@router.post("", response_model=ProjectOut)
def create_project(body: ProjectCreate, user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    p = Project(
        user_id=user.id,
        name=body.name.strip(),
        summary_note=body.summary_note,
        phase_label=body.phase_label,
        milestones_json=json.dumps(body.milestones, ensure_ascii=False),
        feed_keywords_override=json.dumps(body.feed_keywords_override, ensure_ascii=False)
        if body.feed_keywords_override is not None
        else None,
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return project_to_out(p)


@router.get("/{project_id}", response_model=ProjectDetailOut)
def get_project(project_id: str, user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    p = db.get(Project, project_id)
    if not p or p.user_id != user.id:
        raise HTTPException(status_code=404, detail="课题不存在")
    tasks = db.query(Task).filter(Task.project_id == p.id).order_by(Task.created_at.asc()).all()
    base = project_to_out(p)
    return ProjectDetailOut(
        **base.model_dump(),
        tasks=[TaskOut.model_validate(t) for t in tasks],
    )


@router.patch("/{project_id}", response_model=ProjectOut)
def patch_project(
    project_id: str,
    body: ProjectPatch,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    p = db.get(Project, project_id)
    if not p or p.user_id != user.id:
        raise HTTPException(status_code=404, detail="课题不存在")
    if body.name is not None:
        p.name = body.name.strip()
    if body.summary_note is not None:
        p.summary_note = body.summary_note
    if body.phase_label is not None:
        p.phase_label = body.phase_label
    if body.milestones is not None:
        p.milestones_json = json.dumps(body.milestones, ensure_ascii=False)
    if body.feed_keywords_override is not None:
        p.feed_keywords_override = json.dumps(body.feed_keywords_override, ensure_ascii=False)
    db.commit()
    db.refresh(p)
    return project_to_out(p)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(project_id: str, user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    p = db.get(Project, project_id)
    if not p or p.user_id != user.id:
        raise HTTPException(status_code=404, detail="课题不存在")
    db.delete(p)
    db.commit()
    return None


@router.post("/{project_id}/tasks", response_model=TaskOut)
def create_task(
    project_id: str,
    body: TaskCreate,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    p = db.get(Project, project_id)
    if not p or p.user_id != user.id:
        raise HTTPException(status_code=404, detail="课题不存在")
    t = Task(
        project_id=p.id,
        title=body.title.strip(),
        task_type=body.task_type,
        due_date=body.due_date,
    )
    db.add(t)
    db.commit()
    db.refresh(t)
    return TaskOut.model_validate(t)


@router.patch("/tasks/{task_id}", response_model=TaskOut)
def patch_task(
    task_id: str,
    body: TaskPatch,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    from datetime import datetime

    from app.models import UserPreference

    t = db.get(Task, task_id)
    if not t:
        raise HTTPException(status_code=404, detail="任务不存在")
    p = db.get(Project, t.project_id)
    if not p or p.user_id != user.id:
        raise HTTPException(status_code=404, detail="任务不存在")
    if body.completed is not None:
        if body.completed:
            if t.completed_at is None:
                t.completed_at = datetime.utcnow()
                pref = db.get(UserPreference, user.id)
                if pref:
                    apply_habit_completion_reward(pref, t)
        else:
            t.completed_at = None
            clear_xp_claim_on_reopen(t)
    db.commit()
    db.refresh(t)
    return TaskOut.model_validate(t)
