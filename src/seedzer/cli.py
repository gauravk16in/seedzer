from __future__ import annotations
import argparse
import datetime as dt
from . import db
from .parser import parse
from .engine import suggest_slots, cascade


def main() -> None:
    ap = argparse.ArgumentParser(prog="seedzer", description="Smart to-do assistant")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("tui", help="launch the TUI (default)")
    p = sub.add_parser("add", help="add a task from natural language")
    p.add_argument("text")
    sub.add_parser("list", help="list open tasks")
    p = sub.add_parser("agenda", help="tasks for a day")
    p.add_argument("date", nargs="?", default=dt.date.today().isoformat())
    sub.add_parser("seeds", help="list Seedzer inbox")
    p = sub.add_parser("suggest", help="suggest slots for a seed")
    p.add_argument("seed_id", type=int)
    p = sub.add_parser("schedule", help="schedule a seed")
    p.add_argument("seed_id", type=int)
    p.add_argument("date")
    p.add_argument("time")
    p = sub.add_parser("react", help="react to a task")
    p.add_argument("task_id", type=int)
    p.add_argument("reaction", choices=["done", "skipped", "feltbad"])
    args = ap.parse_args()

    con = db.connect()
    if args.cmd in (None, "tui"):
        from .app import SeedzerApp
        SeedzerApp().run()
    elif args.cmd == "add":
        parsed = parse(args.text)
        tid = db.add_task(con, parsed)
        dest = "Seedzer inbox (no date detected)" if parsed.is_seed else \
               f"{parsed.due_date} {parsed.due_time or ''}".strip()
        print(f"[{tid}] {parsed.title}  ->  {dest}  (priority: {parsed.priority})")
    elif args.cmd == "list":
        for r in db.list_tasks(con):
            print(f"[{r['id']}] {r['status']:8} {r['due_date'] or '----'} "
                  f"{r['due_time'] or '   '}  {r['title']}")
    elif args.cmd == "agenda":
        for r in db.tasks_for_day(con, args.date):
            print(f"[{r['id']}] {r['due_time'] or '--:--'}  {r['title']} ({r['status']})")
            hit = cascade(con, r["id"])
            if r["status"] == "open" and hit:
                names = ", ".join(c["title"] for c in hit)
                print(f"      \u26a0 delaying this may disrupt: {names}")
    elif args.cmd == "seeds":
        for r in db.list_tasks(con, kind="seed"):
            print(f"[{r['id']}] {r['title']}")
    elif args.cmd == "suggest":
        for i, s in enumerate(suggest_slots(con), 1):
            print(f"{i}. {s.date} {s.time} ({s.period})  score={s.score}")
        print(f"Use: seedzer schedule {args.seed_id} <date> <time>")
    elif args.cmd == "schedule":
        db.schedule_seed(con, args.seed_id, args.date, args.time)
        print(f"Seed {args.seed_id} scheduled for {args.date} {args.time}")
    elif args.cmd == "react":
        db.set_status(con, args.task_id, args.reaction)
        print(f"Task {args.task_id} -> {args.reaction}")


if __name__ == "__main__":
    main()
