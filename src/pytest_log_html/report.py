from pathlib import Path

import pytest
from _pytest.logging import LoggingPlugin

from pytest_log_html.logging.filter import StepCaptureFilter
from pytest_log_html.logging.record import FormattedLogRecord, PytestLogHtmlLogRecord, format_log_record
from pytest_log_html.exceptions import ContextNotFoundError
from pytest_log_html.results import build_test_results
from pytest_log_html.results.test_case import pytest_reports_to_test_results
from pytest_log_html.results.test_case.model import LogsNode
from pytest_log_html.template import fill_html_template


class ReportPlugin:
    def __init__(self, config: pytest.Config, report_path: str | Path):
        self._report_path = Path(report_path)
        self._reports: list[pytest.TestReport] = []
        self._pytest_logging_plugin: LoggingPlugin = _get_pytest_logging_plugin(config)
        self._filter: StepCaptureFilter = _plug_in_custom_filter(self._pytest_logging_plugin)

    def pytest_runtest_logreport(self, report: pytest.TestReport) -> None:
        self._reports.append(report)

    def pytest_sessionfinish(self) -> None:
        formatted_logs = [format_log_record(log_record, self._pytest_logging_plugin.formatter) for log_record in self.logs]
        logs = build_logs_trees(formatted_logs)
        results = pytest_reports_to_test_results(self._reports, logs)
        test_results = build_test_results(results)
        fill_html_template(test_results, self._report_path)

    @property
    def logs(self) -> list[PytestLogHtmlLogRecord]:
        return self._filter.logs


def _get_pytest_logging_plugin(config: pytest.Config) -> LoggingPlugin:
    logging_plugin = config.pluginmanager.get_plugin("logging-plugin")
    if not isinstance(logging_plugin, LoggingPlugin):
        raise ContextNotFoundError("No pytest logging plugin found.")
    return logging_plugin


def _plug_in_custom_filter(logging_plugin: LoggingPlugin) -> StepCaptureFilter:
    step_capture_filter = StepCaptureFilter()
    logging_plugin.report_handler.addFilter(step_capture_filter)
    return step_capture_filter


class LogsTree:

    def __init__(self):
        self.root = LogsNode(id=-1, name="Logs")
        self.orphans = []

    def _find_node(self, id_: int) -> LogsNode | None:
        """Recursively search for a node with the given ID."""
        def _search(node: LogsNode) -> LogsNode | None:
            for record in node.records:
                if isinstance(record, LogsNode):
                    if record.id == id_:
                        return record
                    found = _search(record)
                    if found:
                        return found
            return None

        return _search(self.root)

    def add_log(self, log_record: FormattedLogRecord) -> bool:
        if log_record.phase.step is None or log_record.phase.step.id is None:
            self.root.records.append(log_record.log)
            return True
        node = self._find_node(log_record.phase.step.id)
        if node:
            node.records.append(log_record.log)
            return True
        if log_record.phase.step.parent_id is None:
            new_node = LogsNode(id=log_record.phase.step.id, name=log_record.phase.step.name, records=[log_record.log])
            self.root.records.append(new_node)
            return True
        parent_node = self._find_node(log_record.phase.step.parent_id)
        if parent_node:
            new_node = LogsNode(id=log_record.phase.step.id, name=log_record.phase.step.name, records=[log_record.log])
            parent_node.records.append(new_node)
            return True
        return False

    def build_tree(self):
        while self.orphans:
            unorganized_logs = []
            for log_record in self.orphans:
                if not self.add_log(log_record):
                    unorganized_logs.append(log_record)
            self.orphans = unorganized_logs


def _build_log_tree(logs: list[FormattedLogRecord]) -> LogsNode:
    tree = LogsTree()
    tree.orphans = logs
    tree.build_tree()
    return tree.root


def build_logs_trees(logs: list[FormattedLogRecord]) -> dict[str, LogsNode]:
    logs_grouped = group_logs_by_phase(logs)
    return {phase: _build_log_tree(logs) for phase, logs in logs_grouped.items()}


def group_logs_by_phase(logs: list[FormattedLogRecord]) -> dict[str, list[FormattedLogRecord]]:
    logs_grouped = {}
    for log in logs:
        logs_grouped.setdefault(log.phase.id, []).append(log)
    return logs_grouped