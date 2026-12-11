from pathlib import Path

import pytest
from _pytest.logging import (
    LoggingPlugin,
)  # This forces us to test this against every pytest version I decide to support :(

from pytest_log_html.exceptions import ContextNotFoundError
from pytest_log_html.template import fill_html_template

from .logging.filter import StepCaptureFilter
from .logging.logs_tree import build_logs_trees
from .logging.record import format_log_record
from .results import build_test_results, pytest_reports_to_test_results


class ReportPlugin:
    def __init__(self, config: pytest.Config, report_path: str | Path):
        self._report_path = Path(report_path)
        self._reports: list[pytest.TestReport] = []
        self._pytest_logging_plugin: LoggingPlugin = _get_pytest_logging_plugin(config)
        self._filter: StepCaptureFilter = _plug_in_custom_filter(self._pytest_logging_plugin)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        self._reports.append(report)

    def pytest_sessionfinish(self) -> None:
        formatted_logs = [
            format_log_record(log_record, self._pytest_logging_plugin.formatter) for log_record in self._filter.logs
        ]
        logs = build_logs_trees(formatted_logs)
        results = pytest_reports_to_test_results(self._reports, logs)
        test_results = build_test_results(results)
        fill_html_template(test_results, self._report_path)


def _get_pytest_logging_plugin(config: pytest.Config) -> LoggingPlugin:
    logging_plugin = config.pluginmanager.get_plugin("logging-plugin")
    if not isinstance(logging_plugin, LoggingPlugin):
        raise ContextNotFoundError("No pytest logging plugin found.")
    return logging_plugin


def _plug_in_custom_filter(logging_plugin: LoggingPlugin) -> StepCaptureFilter:
    step_capture_filter = StepCaptureFilter()
    logging_plugin.report_handler.addFilter(step_capture_filter)
    return step_capture_filter
