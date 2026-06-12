from __future__ import annotations
import json
import sqlite3
import datetime as dt
from .schema import Slot

SLOT_HOURS = {"morning": "09:00", "afternoon": "14:00", "evening": "18:00"}
W_AVAILABILITY, W_PREFERENCE, W_SOONER = 0.5, 0.3, 0.2


def preferred_period(con: sqlite3.Connection) -> str:
    """Learn the user's most productive period from completed-task history."""
    rows = con.execute(
        "SELECT t.due_time FROM events e JOIN tasks t ON t.id=e.task_id "
        "WHERE e.event_type='done' AND t.due_time IS NOT NULL"
    ).fetchall()
    counts = {"morning": 0, "afternoon": 0, "evening": 0}
    for (t,) in rows:
        h = int(t[:2])
        counts["morning" if h < 12 else "afternoon" if h < 17 else "evening"] += 1
    return max(counts, key=counts.get) if any(counts.values()) else "evening"


def suggest_slots(con: sqlite3.Connection, days: int = 7, top: int = 3) -> list[Slot]:
    pref = preferred_period(con)
    busy = {(r["due_date"], r["due_time"][:2] if r["due_time"] else None)
            for r in con.execute(
                "SELECT due_date, due_time FROM tasks WHERE kind='task' AND status='open'")}
    slots: list[Slot] = []
    today = dt.date.today()
    for d in range(1, days + 1):
        date = (today + dt.timedelta(days=d)).isoformat()
        for period, hhmm in SLOT_HOURS.items():
            free = (date, hhmm[:2]) not in busy
            score = (W_AVAILABILITY * (1.0 if free else 0.0)
                     + W_PREFERENCE * (1.0 if period == pref else 0.4)
                     + W_SOONER * (1.0 - d / (days + 1)))
            slots.append(Slot(date=date, time=hhmm, period=period, score=round(score, 3)))
    return sorted(slots, key=lambda s: s.score, reverse=True)[:top]


def cascade(con: sqlite3.Connection, task_id: int) -> list[sqlite3.Row]:
    """Return all downstream tasks affected if task_id slips (BFS over the DAG)."""
    rows = con.execute("SELECT id, title, depends_on FROM tasks WHERE kind='task'").fetchall()
    children: dict[int, list[sqlite3.Row]] = {}
    for r in rows:
        for dep in json.loads(r["depends_on"] or "[]"):
            children.setdefault(dep, []).append(r)
    affected, queue, seen = [], [task_id], {task_id}
    while queue:
        for child in children.get(queue.pop(0), []):
            if child["id"] not in seen:
                seen.add(child["id"])
                affected.append(child)
                queue.append(child["id"])
    return affected
