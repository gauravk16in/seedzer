from __future__ import annotations

import datetime as dt
import re
import sqlite3

from . import db
from .parser import is_smalltalk, parse

AGENDA_QUERY_RE = re.compile(r"\b(agenda|schedule|what do i have|today'?s tasks|my tasks|what'?s on my schedule)\b", re.I)
SEED_QUERY_RE = re.compile(r"\b(seeds?|inbox)\b", re.I)
SUGGEST_QUERY_RE = re.compile(r"\b(suggest|best time|when should i do it|slot)\b", re.I)
DATE_RE = re.compile(r"\b\d{4}-\d{2}-\d{2}\b")



def _latest_user_text(messages: list[dict]) -> str:
    for message in reversed(messages):
        if isinstance(message, dict) and message.get("role") == "user":
            return str(message.get("content", ""))
    if messages:
        last = messages[-1]
        if isinstance(last, dict):
            return str(last.get("content", ""))
    return ""



def _format_rows(rows: list[sqlite3.Row]) -> str:
    if not rows:
        return "No tasks."
    return "\n".join(f"[{row['id']}] {row['due_time'] or '--:--'} {row['title']}" for row in rows)



def _format_seed_rows(rows: list[sqlite3.Row]) -> str:
    if not rows:
        return "No seeds."
    return "\n".join(f"[{row['id']}] {row['title']}" for row in rows)



def run_agent(con: sqlite3.Connection, messages: list[dict], log_cb=None) -> str:
    text = _latest_user_text(messages).strip()
    if not text:
        return "Enter a task."

    if is_smalltalk(text):
        return "How can I help?"

    lowered = text.lower()
    today = dt.date.today().isoformat()

    if AGENDA_QUERY_RE.search(lowered):
        date = today
        match = DATE_RE.search(text)
        if match:
            date = match.group(0)
        rows = db.tasks_for_day(con, date)
        return f"{date}:\n" + _format_rows(rows)

    if SEED_QUERY_RE.search(lowered):
        return _format_seed_rows(db.list_tasks(con, kind="seed"))

    if SUGGEST_QUERY_RE.search(lowered):
        from .engine import suggest_slots

        slots = suggest_slots(con)
        if not slots:
            return "No available slots."
        return "\n".join(
            f"{i}. {slot.date} {slot.time} ({slot.period}, {slot.score})" for i, slot in enumerate(slots, 1)
        )

    parsed = parse(text)
    tid = db.add_task(con, parsed)
    if parsed.is_seed:
        return f"#{tid}: {parsed.title} (inbox)"

    due_date = parsed.due_date or ""
    due_time = parsed.due_time or ""
    when = f"{due_date} {due_time}".strip()
    return f"#{tid}: {parsed.title} ({when}, {parsed.priority})"
