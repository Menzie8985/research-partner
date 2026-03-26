from __future__ import annotations

from datetime import date, datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, EmailStr, Field


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"


class RegisterIn(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class LoginIn(BaseModel):
    email: EmailStr
    password: str


class GamificationOut(BaseModel):
    visible: bool
    xp: Optional[int] = None
    level: Optional[int] = None
    habit_streak_days: Optional[int] = None


class PreferencesOut(BaseModel):
    ui_theme: Literal["academic", "companion"]
    gamification_mode: Literal["off", "streak_only", "light_partner"]
    feed_keywords: List[str]
    feed_max_results: int
    gamification: GamificationOut


class PreferencesPatch(BaseModel):
    ui_theme: Optional[Literal["academic", "companion"]] = None
    gamification_mode: Optional[Literal["off", "streak_only", "light_partner"]] = None
    feed_keywords: Optional[List[str]] = None
    feed_max_results: Optional[int] = Field(default=None, ge=1, le=30)


class MeOut(BaseModel):
    id: str
    email: str
    preferences: PreferencesOut


class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    summary_note: str = ""
    phase_label: str = ""
    milestones: List[str] = []
    feed_keywords_override: Optional[List[str]] = None


class ProjectPatch(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=255)
    summary_note: Optional[str] = None
    phase_label: Optional[str] = None
    milestones: Optional[List[str]] = None
    feed_keywords_override: Optional[List[str]] = None


class ProjectOut(BaseModel):
    id: str
    name: str
    summary_note: str
    phase_label: str
    milestones: List[str]
    feed_keywords_override: Optional[List[str]]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class TaskCreate(BaseModel):
    title: str = Field(min_length=1, max_length=512)
    task_type: Literal["deadline", "habit"] = "deadline"
    due_date: Optional[date] = None


class TaskOut(BaseModel):
    id: str
    title: str
    task_type: str
    due_date: Optional[date]
    completed_at: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class TaskPatch(BaseModel):
    completed: Optional[bool] = None


class ProjectDetailOut(ProjectOut):
    tasks: List[TaskOut]


class SessionCreate(BaseModel):
    project_id: Optional[str] = None


class SessionPatch(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=255)
    project_id: Optional[str] = None


class SessionOut(BaseModel):
    id: str
    title: str
    project_id: Optional[str]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: str
    role: str
    content: str
    attachment_summary: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class ChatMessageIn(BaseModel):
    content: str = Field(min_length=1, max_length=32000)
    attachment_file_ids: List[str] = []


class ChatMessageOut(BaseModel):
    user_message: MessageOut
    assistant_message: MessageOut


class LiteratureSearchIn(BaseModel):
    source: Literal["pubmed", "arxiv", "semantic_scholar"]
    query: str = Field(min_length=1, max_length=500)
    max_results: int = Field(default=8, ge=1, le=30)


class LiteratureItem(BaseModel):
    title: str
    url: str
    authors: Optional[str] = None
    published: Optional[str] = None
    venue: Optional[str] = None
    source: str
    extra_id: Optional[str] = None


class LiteratureSearchOut(BaseModel):
    items: List[LiteratureItem]
    error: Optional[str] = None


class FeedRefreshIn(BaseModel):
    sources: List[Literal["pubmed", "arxiv", "semantic_scholar"]] = ["pubmed", "arxiv"]
    project_id: Optional[str] = None


class FeedRefreshOut(BaseModel):
    results: List[Dict[str, Any]]
    fetched_at: datetime


class FileUploadOut(BaseModel):
    id: str
    original_name: str
    size_bytes: int
    text_excerpt: Optional[str]
    mime_type: str
