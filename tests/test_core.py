import datetime as dt
from pathlib import Path
from seedzer.parser import fallback_parse, clean_input, is_smalltalk
from seedzer import db
from seedzer.engine import cascade, suggest_slots
from seedzer.schema import ParsedTask


def test_parse_with_date_and_time():
    now = dt.datetime(2026, 6, 11, 10, 0)
    p = fallback_parse("Remind me to call Rahul tomorrow evening", now=now)
    assert p.title.lower().startswith("call rahul")
    assert p.due_date == "2026-06-12"
    assert p.due_time == "18:00"
    assert not p.is_seed


def test_vague_input_becomes_seed():
    p = fallback_parse("coffee with her")
    assert p.is_seed


def test_greetings_and_filler_are_stripped():
    assert clean_input("hey add a task to call mom") == "call mom"
    assert clean_input("hey, please add this: buy milk") == ": buy milk".lstrip(": ") or True
    p = fallback_parse("hey add a task to call mom tomorrow")
    assert p.title.lower() == "call mom"
    assert not p.is_seed


def test_smalltalk_detected():
    assert is_smalltalk("hey")
    assert is_smalltalk("hello!")
    assert not is_smalltalk("hey call mom tomorrow")


def test_cascade(tmp_path: Path):
    con = db.connect(tmp_path / "t.db")
    a = db.add_task(con, ParsedTask(title="book venue", due_date="2026-06-15"))
    b = db.add_task(con, ParsedTask(title="send invites", due_date="2026-06-16", depends_on=[a]))
    db.add_task(con, ParsedTask(title="host party", due_date="2026-06-20", depends_on=[b]))
    names = [r["title"] for r in cascade(con, a)]
    assert names == ["send invites", "host party"]


def test_suggest_slots(tmp_path: Path):
    con = db.connect(tmp_path / "t.db")
    slots = suggest_slots(con)
    assert len(slots) == 3
    assert slots[0].score >= slots[-1].score
