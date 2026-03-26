import json
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import CurrentUser
from app.models import UserPreference
from app.schemas import GamificationOut, MeOut, PreferencesOut, PreferencesPatch

router = APIRouter(prefix="/me", tags=["me"])


def _parse_keywords(raw: str) -> list[str]:
    try:
        k = json.loads(raw or "[]")
        return k if isinstance(k, list) else []
    except json.JSONDecodeError:
        return []


def _pref_out(pref: UserPreference) -> PreferencesOut:
    kws = _parse_keywords(pref.feed_keywords)
    mode = pref.gamification_mode
    if mode == "off":
        g = GamificationOut(visible=False)
    elif mode == "streak_only":
        g = GamificationOut(visible=True, habit_streak_days=pref.habit_streak_days)
    else:
        g = GamificationOut(
            visible=True,
            xp=pref.xp,
            level=pref.level,
            habit_streak_days=pref.habit_streak_days,
        )
    return PreferencesOut(
        ui_theme=pref.ui_theme,
        gamification_mode=pref.gamification_mode,
        feed_keywords=kws,
        feed_max_results=pref.feed_max_results,
        gamification=g,
    )


@router.get("", response_model=MeOut)
def read_me(user: CurrentUser, db: Annotated[Session, Depends(get_db)]):
    pref = db.get(UserPreference, user.id)
    if not pref:
        pref = UserPreference(user_id=user.id, feed_keywords="[]")
        db.add(pref)
        db.commit()
        db.refresh(pref)
    return MeOut(id=user.id, email=user.email, preferences=_pref_out(pref))


@router.patch("/preferences", response_model=PreferencesOut)
def patch_preferences(
    body: PreferencesPatch,
    user: CurrentUser,
    db: Annotated[Session, Depends(get_db)],
):
    pref = db.get(UserPreference, user.id)
    if not pref:
        raise HTTPException(status_code=400, detail="偏好不存在")
    if body.ui_theme is not None:
        pref.ui_theme = body.ui_theme
    if body.gamification_mode is not None:
        pref.gamification_mode = body.gamification_mode
    if body.feed_keywords is not None:
        pref.feed_keywords = json.dumps(body.feed_keywords, ensure_ascii=False)
    if body.feed_max_results is not None:
        pref.feed_max_results = body.feed_max_results
    db.commit()
    db.refresh(pref)
    return _pref_out(pref)
