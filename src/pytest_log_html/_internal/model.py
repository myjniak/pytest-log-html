# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
from dataclasses import dataclass, field
from enum import StrEnum
from pathlib import Path

from pytest_log_html.context import RuntimeLogTree, When


class Outcome(StrEnum):
    """Enum for test outcomes."""

    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    XFAILED = "xfailed"
    XPASSED = "xpassed"


@dataclass
class CallResultLogs:
    caplog: str
    stdout: str
    stderr: str
    longrepr: str | None = None
    tree: RuntimeLogTree | None = None

    def __str__(self) -> str:
        logs = []
        if self.stdout:
            logs.append(f"Captured stdout:\n{self.stdout}")
        if self.stderr:
            logs.append(f"Captured stderr:\n{self.stderr}")
        if self.longrepr:
            logs.append(self.longrepr)
        return "\n\n".join(logs)

    @property
    def is_not_empty(self) -> bool:
        has_records = bool(self.tree and self.tree.records)
        return bool(self.caplog) or bool(self.stdout) or bool(self.stderr) or bool(self.longrepr) or has_records


@dataclass
class CallResultTiming:
    duration: float
    start: float
    end: float


@dataclass
class CallResult:
    fspath: Path
    name: str
    when: When
    outcome: Outcome
    logs: CallResultLogs
    timing: CallResultTiming

    @property
    def node_id(self) -> str:
        return f"{self.fspath}::{self.name}::{self.when}"


@dataclass
class TestCase:
    setup: CallResult | None = None
    call: CallResult | None = None
    teardown: CallResult | None = None

    @property
    def outcome(self) -> Outcome:
        outcomes = []
        if self.setup:
            outcomes.append(self.setup.outcome)
        if self.call:
            outcomes.append(self.call.outcome)
        if self.teardown:
            outcomes.append(self.teardown.outcome)
        if Outcome.FAILED in outcomes:
            return Outcome.FAILED
        if Outcome.SKIPPED in outcomes:
            return Outcome.SKIPPED
        return Outcome.PASSED

    @property
    def fspath(self) -> Path:
        if self.setup:
            return self.setup.fspath
        if self.call:
            return self.call.fspath
        if self.teardown:
            return self.teardown.fspath
        return Path()

    @property
    def suite_path(self) -> list[str]:
        return list(self.fspath.parts)

    @property
    def start(self) -> float:
        if self.setup:
            return self.setup.timing.start
        if self.call:
            return self.call.timing.start
        if self.teardown:
            return self.teardown.timing.start
        return 0.0

    @property
    def end(self) -> float:
        if self.teardown:
            return self.teardown.timing.end
        if self.call:
            return self.call.timing.end
        if self.setup:
            return self.setup.timing.end
        return 0.0

    @property
    def duration(self) -> float:
        total = 0.0
        if self.setup:
            total += self.setup.timing.duration
        if self.call:
            total += self.call.timing.duration
        if self.teardown:
            total += self.teardown.timing.duration
        return total

    @property
    def name(self) -> str:
        if self.call:
            return self.call.name
        if self.teardown:
            return self.teardown.name
        if self.setup:
            return self.setup.name
        return ""


@dataclass
class TestSuite:
    name: str
    suites: dict[str, "TestSuite"] = field(default_factory=dict)
    tests: list[TestCase] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.tests) + sum(len(suite) for suite in self.suites.values())

    @property
    def outcome(self) -> Outcome:
        outcomes = [test.outcome for test in self.tests] + [suite.outcome for suite in self.suites.values()]
        if Outcome.FAILED in outcomes:
            return Outcome.FAILED
        return Outcome.PASSED

    @property
    def start(self) -> float:
        return min([test.start for test in self.tests] or [suite.start for suite in self.suites.values()])

    @property
    def end(self) -> float:
        return max([test.end for test in self.tests] or [suite.end for suite in self.suites.values()])

    @property
    def duration(self) -> float:
        suites_duration = sum([suite.duration for suite in self.suites.values()])
        tests_duration = sum([test.duration for test in self.tests])
        return suites_duration + tests_duration


@dataclass
class TestResults:
    suites: dict[str, TestSuite] = field(default_factory=dict)

    def __len__(self) -> int:
        return sum(len(suite) for suite in self.suites.values())
