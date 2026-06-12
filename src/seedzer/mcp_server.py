from __future__ import annotations
import json
from mcp.server.fastmcp import FastMCP
from . import db
from .schema import ParsedTask

# Initialize FastMCP server
mcp = FastMCP("Seedzer")

@mcp.tool()
def seedzer_add_task(title: str, due_date: str | None = None, due_time: str | None = None, priority: str = "med", notes: str = "") -> str:
    """Add a new task or vague seed to Seedzer.
    
    Args:
        title: The task description
        due_date: YYYY-MM-DD or None
        due_time: HH:MM or None
        priority: low, med, or high
        notes: Optional extra info
    """
    con = db.connect()
    p = ParsedTask(title=title, due_date=due_date, due_time=due_time, priority=priority, notes=notes)
    tid = db.add_task(con, p)
    return f"Successfully added task '{title}' with ID {tid}."

@mcp.tool()
def seedzer_list_agenda(date: str) -> str:
    """Get all tasks scheduled for a specific date.
    
    Args:
        date: YYYY-MM-DD
    """
    con = db.connect()
    rows = db.tasks_for_day(con, date)
    if not rows:
        return f"No tasks for {date}."
    return json.dumps([dict(r) for r in rows], indent=2)

@mcp.tool()
def seedzer_get_seeds() -> str:
    """Get all vague ideas (seeds) that need to be scheduled."""
    con = db.connect()
    rows = db.list_tasks(con, kind="seed")
    if not rows:
        return "No seeds pending."
    return json.dumps([dict(r) for r in rows], indent=2)

@mcp.tool()
def seedzer_schedule_seed(task_id: int, date: str, time: str) -> str:
    """Schedule a task to a specific date and time.
    
    Args:
        task_id: ID of the task
        date: YYYY-MM-DD
        time: HH:MM
    """
    con = db.connect()
    db.schedule_seed(con, task_id, date, time)
    return f"Scheduled task {task_id} for {date} at {time}."

def main():
    mcp.run()

if __name__ == "__main__":
    main()
