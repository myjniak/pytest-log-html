from pathlib import Path

import pytest

from pytest_log_html.results.test_case.model import CallResult, CallResultLogs, CallResultTiming, TestCase, LogsNode
from pytest_log_html.results.test_case.outcome import get_outcome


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
        tree=logs_tree
    )
    return CallResult(
        fspath=Path(report.fspath),
        name=report.head_line,
        when=report.when,
        outcome=outcome,
        logs=logs,
        timing=CallResultTiming(duration=report.duration, start=report.start, end=report.stop),
    )


def pytest_reports_to_test_results(reports: list[pytest.TestReport], logs: dict[str, LogsNode]) -> list[TestCase]:
    results: dict[str, TestCase] = {}
    for report in reports:
        logs_node = logs.get(f"{report.nodeid}::{report.when}")
        result = results.setdefault(report.nodeid, TestCase())
        call_result = create_call_result(report, logs_node)
        match call_result.when:
            case "setup":
                result.setup = call_result
            case "call":
                result.call = call_result
            case "teardown":
                result.teardown = call_result
    return list(results.values())
