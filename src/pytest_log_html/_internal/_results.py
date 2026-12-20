# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
from pathlib import Path

import pytest

from pytest_log_html._internal.model import (
    CallResult,
    CallResultLogs,
    CallResultTiming,
    Outcome,
    TestCase,
    TestResults,
    TestSuite,
)
from pytest_log_html.context import RuntimeLogTree


def build_test_results(results: list[TestCase]) -> TestResults:
    test_results = TestResults()
    for result in results:
        if len(result.suite_path) == 0:
            continue
        master_suite = result.suite_path[0]
        test_suite = test_results.suites.setdefault(master_suite, TestSuite(name=master_suite))
        for subsuite in result.suite_path[1:]:
            test_suite = test_suite.suites.setdefault(subsuite, TestSuite(name=subsuite))
        test_suite.tests.append(result)
    return test_results


def pytest_reports_to_test_results(reports: list[pytest.TestReport], logs: dict[str, RuntimeLogTree]) -> list[TestCase]:
    results: dict[str, TestCase] = {}
    for report in reports:
        logs_node = logs.get(f"{report.nodeid}::{report.when}")
        result = results.setdefault(report.nodeid, TestCase())
        call_result = _create_call_result(report, logs_node)
        match call_result.when:
            case "setup":
                result.setup = call_result
            case "call":
                result.call = call_result
            case "teardown":
                result.teardown = call_result
    return list(results.values())


def _create_call_result(report: pytest.TestReport, logs_tree: RuntimeLogTree | None = None) -> CallResult:
    stdout = "".join(content for _, content in report.get_sections(f"Captured stdout {report.when}"))
    stderr = "".join(content for _, content in report.get_sections(f"Captured stderr {report.when}"))
    caplog = "\n".join(content for _, content in report.get_sections(f"Captured log {report.when}"))
    outcome = _get_outcome(report)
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


def _get_outcome(report: pytest.TestReport) -> Outcome:
    if hasattr(report, "wasxfail"):
        if report.outcome in ["passed", "failed"]:
            return Outcome.XPASSED
        if report.outcome == "skipped":
            return Outcome.XFAILED
    return Outcome(report.outcome)
