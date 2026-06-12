from __future__ import annotations
from typing import Literal
from pydantic import BaseModel, Field


class ParsedTask(BaseModel):
    title: str
    due_date: str | None = None          # YYYY-MM-DD
    due_time: str | None = None          # HH:MM
    priority: Literal["low", "med", "high"] = "med"
    depends_on: list[int] = Field(default_factory=list)
    notes: str = ""

    @property
    def is_seed(self) -> bool:
        """No concrete date means it's a vague idea -> Seedzer inbox."""
        return self.due_date is None


class Slot(BaseModel):
    date: str
    time: str
    period: str
    score: float
