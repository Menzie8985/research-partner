from __future__ import annotations

from datetime import date

from app.models import GamificationMode, Task, TaskType, UserPreference


def _today_str() -> str:
    return date.today().isoformat()


def _bump_streak_if_new_day(pref: UserPreference) -> None:
    today = _today_str()
    last = pref.last_habit_activity_date
    if last == today:
        return
    if last:
        try:
            last_d = date.fromisoformat(last)
            delta = (date.today() - last_d).days
            if delta == 1:
                pref.habit_streak_days += 1
            elif delta > 1:
                pref.habit_streak_days = 1
        except ValueError:
            pref.habit_streak_days = 1
    else:
        pref.habit_streak_days = 1
    pref.last_habit_activity_date = today


def apply_habit_completion_reward(pref: UserPreference, task: Task) -> None:
    if pref.gamification_mode == GamificationMode.off.value:
        return
    if task.task_type != TaskType.habit.value:
        return
    if task.xp_claimed:
        return
    if pref.gamification_mode == GamificationMode.streak_only.value:
        _bump_streak_if_new_day(pref)
        task.xp_claimed = True
        return
    if pref.gamification_mode == GamificationMode.light_partner.value:
        _bump_streak_if_new_day(pref)
        pref.xp += 15
        pref.level = max(1, pref.xp // 100 + 1)
        task.xp_claimed = True


def clear_xp_claim_on_reopen(task: Task) -> None:
    if task.completed_at is None:
        task.xp_claimed = False
