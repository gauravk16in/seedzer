from __future__ import annotations
import datetime as dt
from rich.text import Text
from textual.app import App, ComposeResult
from textual.containers import Vertical
from textual.widgets import (Header, Footer, TabbedContent, TabPane,
                             Input, RichLog, DataTable)
from . import db
from .engine import suggest_slots, cascade
from .agent import run_agent

LOGO = r"""
  ███████╗███████╗███████╗██████╗ ███████╗███████╗██████╗
  ██╔════╝██╔════╝██╔════╝██╔══██╗╚══███╔╝██╔════╝██╔══██╗
  ███████╗█████╗  █████╗  ██║  ██║  ███╔╝ █████╗  ██████╔╝
  ╚════██║██╔══╝  ██╔══╝  ██║  ██║ ███╔╝  ██╔══╝  ██╔══██╗
  ███████║███████╗███████╗██████╔╝███████╗███████╗██║  ██║
  ╚══════╝╚══════╝╚══════╝╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝
"""
NEON = ["#00ffff", "#00d4ff", "#5aa9ff", "#9d6bff", "#d63bff", "#ff00ff", "#ff4dd2"]


class SeedzerApp(App):
    TITLE = "Seedzer"
    BINDINGS = [("d", "refresh", "Refresh"), ("q", "quit", "Quit")]
    CSS = """
    Screen { background: #0b0b14; }
    Header { background: #14142b; color: #00ffff; }
    Footer { background: #14142b; }
    TabbedContent { background: #0b0b14; }
    Tabs { background: #0b0b14; }
    Tab { color: #8888aa; }
    Tab.-active { color: #00ffff; text-style: bold; }
    RichLog { height: 1fr; background: #0b0b14; border: round #3d3d6b;
              padding: 0 1; }
    Input { dock: bottom; border: tall #ff00ff; background: #14142b;
            color: #e0e0ff; }
    Input:focus { border: tall #00ffff; }
    DataTable { background: #0b0b14; color: #e0e0ff; }
    """

    def __init__(self) -> None:
        super().__init__()
        self.con = db.connect()
        self.chat_history: list[dict] = []

    def compose(self) -> ComposeResult:
        yield Header()
        with TabbedContent():
            with TabPane("\U0001f4ac Chat", id="chat"):
                with Vertical():
                    yield RichLog(id="chatlog", wrap=True, markup=True)
                    yield Input(placeholder="Enter task or command", id="chatin")
            with TabPane("\U0001f4c5 Dashboard", id="dash"):
                yield DataTable(id="week")
            with TabPane("\U0001f5d3 Agenda", id="agenda"):
                with Vertical():
                    yield RichLog(id="agendalog", wrap=True, markup=True)
                    yield Input(placeholder="YYYY-MM-DD (Enter = today)", id="agendain")
            with TabPane("\U0001f331 Seedzer", id="seeds"):
                yield RichLog(id="seedlog", wrap=True, markup=True)
        yield Footer()

    def on_mount(self) -> None:
        log = self.query_one("#chatlog", RichLog)
        for line, color in zip(LOGO.strip("\n").splitlines(), NEON):
            log.write(Text(line, style=f"bold {color}"))
        log.write(Text("  planning assistant", style="italic #8888aa"))
        log.write("")
        self.action_refresh()
        self.set_interval(60, self._check_reminders)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id == "chatin":
            self._handle_chat(event.value)
            event.input.value = ""
        elif event.input.id == "agendain":
            self._render_agenda(event.value or dt.date.today().isoformat())

    def _agent_log(self, text: str) -> None:
        log = self.query_one("#chatlog", RichLog)
        log.write(text)

    def _handle_chat(self, text: str) -> None:
        log = self.query_one("#chatlog", RichLog)
        if not text.strip():
            return
        log.write(f"[bold #00ffff]you \u276f[/] {text}")
        
        self.chat_history.append({"role": "user", "content": text})
        
        response = run_agent(self.con, self.chat_history, log_cb=self._agent_log)
        
        log.write(f"[bold #ff00ff]seedzer \u276f[/] {response}")
        self.action_refresh()

    def action_refresh(self) -> None:
        self._render_week()
        self._render_agenda(dt.date.today().isoformat())
        self._render_seeds()

    def _render_week(self) -> None:
        table = self.query_one("#week", DataTable)
        table.clear(columns=True)
        monday = dt.date.today() - dt.timedelta(days=dt.date.today().weekday())
        days = [monday + dt.timedelta(days=i) for i in range(7)]
        table.add_columns(*[d.strftime("%a %d %b") for d in days])
        cells = [[f"{r['due_time'] or ''} {r['title']}".strip()
                  for r in db.tasks_for_day(self.con, d.isoformat())] for d in days]
        for row in range(max((len(c) for c in cells), default=0)):
            table.add_row(*[c[row] if row < len(c) else "" for c in cells])

    def _render_agenda(self, date: str) -> None:
        log = self.query_one("#agendalog", RichLog)
        log.clear()
        log.write(f"[bold #00ffff]Agenda for {date}[/]")
        rows = db.tasks_for_day(self.con, date)
        if not rows:
            log.write("[#8888aa]Nothing scheduled.[/]")
        for r in rows:
            log.write(f"[{r['id']}] {r['due_time'] or '--:--'}  {r['title']}  ({r['status']})")
            hit = cascade(self.con, r["id"])
            if r["status"] == "open" and hit:
                log.write("   [yellow]\u26a0 delaying this may disrupt: "
                          + ", ".join(c["title"] for c in hit) + "[/yellow]")

    def _render_seeds(self) -> None:
        log = self.query_one("#seedlog", RichLog)
        log.clear()
        seeds = db.list_tasks(self.con, kind="seed")
        if not seeds:
            log.write("[#8888aa]No seeds.[/]")
            return
        for r in seeds:
            log.write(f"[bold #ff00ff]\U0001f331 #{r['id']} {r['title']}[/]")
            for i, s in enumerate(suggest_slots(self.con), 1):
                log.write(f"   {i}. [#00ffff]{s.date} {s.time}[/] ({s.period})  score={s.score}")
            log.write(f"   [dim]schedule it: seedzer schedule {r['id']} <date> <time>[/dim]")

    def _check_reminders(self) -> None:
        now = dt.datetime.now()
        for r in db.tasks_for_day(self.con, now.date().isoformat()):
            if r["status"] == "open" and r["due_time"] == now.strftime("%H:%M"):
                self.bell()
                self.notify(f"{r['title']}", title="Due")
