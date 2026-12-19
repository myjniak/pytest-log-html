from contextvars import ContextVar
from dataclasses import dataclass
from typing import Literal

When = Literal["setup", "call", "teardown"]


@dataclass
class Timing:
    start: float
    end: float

    @property
    def duration(self) -> float:
        return self.end - self.start


@dataclass
class Step:
    id: int
    name: str
    timing: Timing
    parent_id: int | None = None


@dataclass
class CurrentTestPhase:
    nodeid: str
    when: When
    step: Step | None = None

    @property
    def id(self) -> str:
        return f"{self.nodeid}::{self.when}"


current_test_phase: ContextVar[CurrentTestPhase | None] = ContextVar(
    "pytest_log_html_current_test_phase",
    default=None,
)
