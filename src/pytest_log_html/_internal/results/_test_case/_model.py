from dataclasses import dataclass
from pathlib import Path

from pytest_log_html._internal.logging.logs_tree import LogsNode
from pytest_log_html.context import When

from .outcome import Outcome


@dataclass
class CallResultLogs:
    caplog: str
    stdout: str
    stderr: str
    longrepr: str | None = None
    tree: LogsNode | None = None

    def __str__(self) -> str:
        logs = []
        if self.stdout:
            logs.append(f"Captured stdout:\n{self.stdout}")
        if self.stderr:
            logs.append(f"Captured stderr:\n{self.stderr}")
        if self.longrepr:
            logs.append(self.longrepr)
        return "\n\n".join(logs)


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
        if self.setup and self.setup.outcome == Outcome.FAILED:
            return Outcome.FAILED
        if self.call and self.call.outcome == Outcome.FAILED:
            return Outcome.FAILED
        if self.teardown and self.teardown.outcome == Outcome.FAILED:
            return Outcome.FAILED
        if self.call:
            return self.call.outcome
        if self.teardown:
            return self.teardown.outcome
        if self.setup:
            return self.setup.outcome
        return Outcome.PASSED

    @property
    def fspath(self) -> Path:
        if self.setup:
            return self.setup.fspath
        if self.call:
            return self.call.fspath
        if self.teardown:
            return self.teardown.fspath
        return Path("")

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
        if self.setup:
            return self.setup.timing.end
        if self.call:
            return self.call.timing.end
        if self.teardown:
            return self.teardown.timing.end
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
