# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
from dataclasses import dataclass, field

import pytest

from pytest_log_html.context import RuntimeLogTree

from ._test_case import TestCase, create_call_result
from .test_suite import TestSuite


@dataclass
class TestResults:
    suites: dict[str, TestSuite] = field(default_factory=dict)

    def __len__(self) -> int:
        return sum(len(suite) for suite in self.suites.values())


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
        call_result = create_call_result(report, logs_node)
        match call_result.when:
            case "setup":
                result.setup = call_result
            case "call":
                result.call = call_result
            case "teardown":
                result.teardown = call_result
    return list(results.values())
