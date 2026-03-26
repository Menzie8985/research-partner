from __future__ import annotations

import json
from datetime import datetime
from typing import Annotated, List, Optional

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import CurrentUser
from app.models import LiteratureFeedCache, Project, UserPreference
from app.schemas import FeedRefreshIn, FeedRefreshOut, LiteratureSearchIn, LiteratureSearchOut
from app.services.literature_sources import search_literature

router = APIRouter(prefix="/literature", tags=["literature"])


def _keywords_for_user(db: Session, user_id: str, project_id: Optional[str]) -> List[str]:
    pref = db.get(UserPreference, user_id)
    base: list[str] = []
    if pref:
        try:
            base = json.loads(pref.feed_keywords or "[]")
            if not isinstance(base, list):
                base = []
        except json.JSONDecodeError:
            base = []
    if project_id:
        p = db.get(Project, project_id)
        if p and p.user_id == user_id and p.feed_keywords_override:
            try:
                o = json.loads(p.feed_keywords_override)
                if isinstance(o, list) and o:
                    return [str(x).strip() for x in o if str(x).strip()]
            except json.JSONDecodeError:
                pass
    return [str(x).strip() for x in base if str(x).strip()]


@router.post("/search", response_model=LiteratureSearchOut)
def literature_search(body: LiteratureSearchIn, _user: CurrentUser):
    items, err = search_literature(body.source, body.query.strip(), body.max_results)
    return LiteratureSearchOut(items=items, error=err)


@router.post("/feed/refresh", response_model=FeedRefreshOut)
def refresh_feed(
    body: FeedRefreshIn,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    kws = _keywords_for_user(db, user.id, body.project_id)
    if not kws:
        return FeedRefreshOut(
            results=[
                {
                    "source": "—",
                    "error": "请先在设置中配置英文关键词，或在课题中设置覆盖关键词。",
                    "items": [],
                }
            ],
            fetched_at=datetime.utcnow(),
        )
    query = " AND ".join(kws) if len(kws) > 1 else kws[0]
    pref = db.get(UserPreference, user.id)
    max_r = pref.feed_max_results if pref else 8
    results: list[dict] = []
    for src in body.sources:
        items, err = search_literature(src, query, max_r)
        row = LiteratureFeedCache(
            user_id=user.id,
            source=src,
            items_json=json.dumps([i.model_dump() for i in items], ensure_ascii=False),
            error_message=err,
        )
        db.add(row)
        results.append({"source": src, "error": err, "items": [i.model_dump() for i in items]})
    db.commit()
    return FeedRefreshOut(results=results, fetched_at=datetime.utcnow())
