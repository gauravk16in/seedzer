from __future__ import annotations

import datetime as dt
import re
from typing import Literal, cast

import dateparser.search

from .schema import ParsedTask

PRIORITY_WORDS = {"urgent": "high", "asap": "high", "important": "high",
                  "someday": "low", "maybe": "low", "eventually": "low"}
TIME_HINTS = {"morning": "09:00", "noon": "12:00", "afternoon": "14:00",
              "evening": "18:00", "night": "21:00"}

# Leading filler we strip iteratively: greetings, politeness, command phrases.
GREETING = re.compile(r"^(hey|hii?|hello|yo|sup|ok(ay)?|please|pls|so|umm?)[,!.\s]+", re.I)
NOISE = re.compile(
    r"^(remind me to|remember to|i need to|i have to|i want to|todo:?|plan to|plan)\s+", re.I)
COMMAND = re.compile(
    r"^((can|could|will|would) you\s+)?"
    r"(add|create|make|note( down)?|put|set|schedule)"
    r"(\s+(a|an|this|that|new))*"
    r"(\s+(task|todo|to-do|reminder|item))?"
    r"(\s+(to|for|that|about|saying))?\s+", re.I)

# Pure small talk -> the assistant should chat back, not create a task.
SMALLTALK = re.compile(
    r"^(hey|hii?|hello|yo|sup|good (morning|afternoon|evening)|how are you|"
    r"what'?s up|thanks?( you)?|ok(ay)?|cool|nice)[\s!.?]*$", re.I)

DATE_WORDS = re.compile(
    r"\b(today|tomorrow|tonight|monday|tuesday|wednesday|thursday|friday|saturday|sunday|"
    r"january|february|march|april|may|june|july|august|september|october|november|december|"
    r"jan|feb|mar|apr|jun|jul|aug|sep|oct|nov|dec|next|week|weekend|month|year|\d)\b", re.I)
EXPLICIT_TIME = re.compile(r"\d{1,2}:\d{2}|\b\d{1,2}\s*(am|pm)\b", re.I)


def is_smalltalk(text: str) -> bool:
    return bool(SMALLTALK.match(text.strip()))


def clean_input(text: str) -> str:
    """Iteratively strip greetings, politeness and command phrases from the front."""
    t = text.strip()
    prev = None
    while prev != t:
        prev = t
        t = GREETING.sub("", t)
        t = NOISE.sub("", t)
        t = COMMAND.sub("", t)
        t = t.strip()
    return t


def fallback_parse(text: str, now: dt.datetime | None = None) -> ParsedTask:
    now = now or dt.datetime.now()
    title = clean_input(text)

    priority = "med"
    for word, level in PRIORITY_WORDS.items():
        if re.search(rf"\b{word}\b", title, re.I):
            priority = level
            title = re.sub(rf"\b{word}\b", "", title, flags=re.I)

    found = dateparser.search.search_dates(
        title, settings={"PREFER_DATES_FROM": "future", "RELATIVE_BASE": now}
    )
    due_date = due_time = None
    if found:
        # Only trust matches that actually look like dates; dateparser can
        # misread ordinary words (e.g. "her") as dates.
        for phrase, when in reversed(found):
            if DATE_WORDS.search(phrase):
                due_date = when.strftime("%Y-%m-%d")
                # Only take the time if it was explicit (e.g. "5pm", "17:30");
                # otherwise dateparser just echoes the current clock time.
                if EXPLICIT_TIME.search(phrase):
                    due_time = when.strftime("%H:%M")
                title = title.replace(phrase, "")
                break

    for hint, hhmm in TIME_HINTS.items():
        if re.search(rf"\b{hint}\b", text, re.I):
            due_time = due_time or hhmm
            title = re.sub(rf"\b{hint}\b", "", title, flags=re.I)

    title = re.sub(r"\s{2,}", " ", title).strip(" ,.-") or text.strip()
    priority = cast(Literal["low", "med", "high"], priority)
    return ParsedTask(title=title, due_date=due_date, due_time=due_time, priority=priority)


def parse(text: str) -> ParsedTask:
    return fallback_parse(text)
