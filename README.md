# Seedzer CLI

  ███████╗███████╗███████╗██████╗ ███████╗███████╗██████╗
  ██╔════╝██╔════╝██╔════╝██╔══██╗╚══███╔╝██╔════╝██╔══██╗
  ███████╗█████╗  █████╗  ██║  ██║  ███╔╝ █████╗  ██████╔╝
  ╚════██║██╔══╝  ██╔══╝  ██║  ██║ ███╔╝  ██╔══╝  ██╔══██╗
  ███████║███████╗███████╗██████╔╝███████╗███████╗██║  ██║
  ╚══════╝╚══════╝╚══════╝╚═════╝ ╚══════╝╚══════╝╚═╝  ╚═╝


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

Snapshots:

1. Chat Interface

<img width="1355" height="678" alt="image" src="https://github.com/user-attachments/assets/c8d88133-1adb-4ab6-a94f-da904f4058f5" />

2. Calendar

<img width="1355" height="678" alt="image" src="https://github.com/user-attachments/assets/136af25c-593d-46a7-b7ae-de80a01e6706" />

3. Seeds

<img width="1355" height="678" alt="image" src="https://github.com/user-attachments/assets/6c20896a-9147-4b68-a002-0f97312d99ed" />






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
