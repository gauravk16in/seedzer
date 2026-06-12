# Seedzer CLI

LOGO = """
  ███████╗███████╗███████╗██████╗ ███████╗███████╗██████╗
  ██╔════╝██╔════╝██╔════╝██╔══██╗╚══███╔╝██╔════╝██╔══██╗
  ███████╗█████╗  █████╗  ██║  ██║  ███╔╝ █████╗  ██████╔╝
  ╚════██║██╔══╝  ██╔══╝  ██║  ██║ ███╔╝  ██╔══╝  ██╔══██╗
  ███████║███████╗███████╗██████╔╝███████╗███████╗██║  ██║
  ╚══════╝╚══════╝╚══════╝╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝
"""
NEON = ["#00ffff", "#00d4ff", "#5aa9ff", "#9d6bff", "#d63bff", "#ff00ff", "#ff4dd2"]

An offline-first to-do app you talk to. Capture tasks in natural language, see your week at a glance, understand the ripple effects of delays, and let Seedzer suggest the best time for unsure ideas, doing all is very easy with Seedzer.

## Features

- **Chat input**: type `Remind me to call Rahul tomorrow evening` and it becomes a structured task (title, date, time, priority).
- **Seedzer inbox**: vague ideas like `coffee with her` are parked as seeds; Seedzer scores time slots over the next 7 days (availability + your learned time-of-day preference + sooner-is-better) and suggests the top 3.
- **Dashboard**: weekly table calendar in the terminal.
- **Agenda**: per-day task list with dependency-aware warnings ("delaying X may disrupt Y, Z").
- **Reminders**: terminal bell + notification when a task is due (while the TUI is open).
- **Reactions**: mark tasks done / skipped / feltbad; stored in an append-only events log that feeds the preference model.

## Setup

```bash
`python -m venv .venv && source .venv/bin/activate`
source .venv/bin/activate
pytest
```

## Usage

Launch the TUI:

```bash
seedzer
```

Quick commands:

```bash
seedzer add "call Neha tomorrow evening"
seedzer add "coffee with her"          # goes to the Seedzer inbox
seedzer list
seedzer agenda 2026-06-12
seedzer seeds
seedzer suggest 2
seedzer schedule 2 2026-06-13 18:00
seedzer react 1 done
```

## Offline parsing

Seedzer uses the local rule-based parser in `src/seedzer/parser.py` and stores tasks in `~/.seedzer.db` (SQLite).


With Seedzer you don't need to spend AI credits anymore as this one works offline.
No API key, no Ollama host, and no network call are required.

/bye