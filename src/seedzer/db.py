from __future__ import annotations
import json
import sqlite3
import datetime as dt
from pathlib import Path
from .schema import ParsedTask

DB_PATH = Path.home() / ".seedzer.db"



def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    con = sqlite3.connect(path)
    con.row_factory = sqlite3.Row
    con.execute("""CREATE TABLE IF NOT EXISTS tasks(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        due_date TEXT, due_time TEXT,
        priority TEXT DEFAULT 'med',
        depends_on TEXT DEFAULT '[]',
        kind TEXT DEFAULT 'task',
        status TEXT DEFAULT 'open',
        notes TEXT DEFAULT '')""")
    con.execute("""CREATE TABLE IF NOT EXISTS events(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        task_id INTEGER NOT NULL,
        event_type TEXT NOT NULL,
        ts TEXT NOT NULL)""")
    con.commit()
    return con


def add_task(con: sqlite3.Connection, p: ParsedTask) -> int:
    kind = "seed" if p.is_seed else "task"
    cur = con.execute(
        "INSERT INTO tasks(title, due_date, due_time, priority, depends_on, kind, notes) "
        "VALUES (?,?,?,?,?,?,?)",
        (p.title, p.due_date, p.due_time, p.priority, json.dumps(p.depends_on), kind, p.notes),
    )
    con.commit()
    add_event(con, cur.lastrowid, "created")
    return cur.lastrowid


def list_tasks(con: sqlite3.Connection, kind: str = "task") -> list[sqlite3.Row]:
    return con.execute(
        "SELECT * FROM tasks WHERE kind=? ORDER BY due_date, due_time", (kind,)
    ).fetchall()


def tasks_for_day(con: sqlite3.Connection, date: str) -> list[sqlite3.Row]:
    return con.execute(
        "SELECT * FROM tasks WHERE kind='task' AND due_date=? ORDER BY due_time", (date,)
    ).fetchall()


def set_status(con: sqlite3.Connection, task_id: int, status: str) -> None:
    con.execute("UPDATE tasks SET status=? WHERE id=?", (status, task_id))
    con.commit()
    add_event(con, task_id, status)


def schedule_seed(con: sqlite3.Connection, seed_id: int, date: str, time: str) -> None:
    con.execute(
        "UPDATE tasks SET kind='task', due_date=?, due_time=? WHERE id=?",
        (date, time, seed_id),
    )
    con.commit()
    add_event(con, seed_id, "scheduled")


def add_event(con: sqlite3.Connection, task_id: int, event_type: str) -> None:
    con.execute(
        "INSERT INTO events(task_id, event_type, ts) VALUES (?,?,?)",
        (task_id, event_type, dt.datetime.now().isoformat(timespec="seconds")),
    )
    con.commit()
