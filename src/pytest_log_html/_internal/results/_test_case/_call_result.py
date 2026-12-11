from pathlib import Path

import pytest

from pytest_log_html._internal.logging.logs_tree import LogsNode
from pytest_log_html._internal.results._test_case.outcome import get_outcome

from ._model import (
    CallResult,
    CallResultLogs,
    CallResultTiming,
)


def create_call_result(report: pytest.TestReport, logs_tree: LogsNode | None = None) -> CallResult:
    stdout = "".join(content for _, content in report.get_sections(f"Captured stdout {report.when}"))
    stderr = "".join(content for _, content in report.get_sections(f"Captured stderr {report.when}"))
    caplog = "\n".join(content for _, content in report.get_sections(f"Captured log {report.when}"))
    outcome = get_outcome(report)
    logs = CallResultLogs(
        caplog=caplog,
        stdout=stdout,
        stderr=stderr,
        longrepr=str(report.longrepr) if report.longrepr is not None else None,
        tree=logs_tree,
    )
    return CallResult(
        fspath=Path(report.fspath),
        name=report.head_line or "",
        when=report.when,
        outcome=outcome,
        logs=logs,
        timing=CallResultTiming(duration=report.duration, start=report.start, end=report.stop),
    )
