# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
import logging

from pytest_log_html._internal.logging.formatter import format_log_record
from pytest_log_html.context import RuntimeLogTree, current_test_phase
from pytest_log_html.exceptions import ContextNotFoundError


class StepCaptureFilter(logging.Filter):
    def __init__(self, formatter: logging.Formatter) -> None:
        super().__init__()
        self._formatter = formatter
        self.logs: dict[str, RuntimeLogTree] = {}

    def filter(self, record: logging.LogRecord) -> bool:
        formatted_record = format_log_record(record, self._formatter)
        phase = current_test_phase.get()
        if phase is None:
            msg = "No current test phase set in context."
            raise ContextNotFoundError(msg)
        if isinstance(phase, RuntimeLogTree) and phase.id not in self.logs:
            self.logs[phase.id] = phase
        phase.records.append(formatted_record)
        return True
