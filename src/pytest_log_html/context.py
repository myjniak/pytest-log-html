# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
from __future__ import annotations

from contextvars import ContextVar
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Literal

if TYPE_CHECKING:
    from markupsafe import Markup

When = Literal["setup", "call", "teardown"]


@dataclass
class LogRecord:
    message: Markup
    level: int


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
    root: RuntimeLogTree
    records: list[Step | LogRecord] = field(default_factory=list)


@dataclass
class RuntimeLogTree:
    nodeid: str
    when: When
    records: list[Step | LogRecord] = field(default_factory=list)

    @property
    def id(self) -> str:
        return f"{self.nodeid}::{self.when}"


current_test_phase: ContextVar[RuntimeLogTree | Step | None] = ContextVar(
    "pytest_log_html_current_test_phase",
    default=None,
)
