# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT

import logging

from ansi2html import Ansi2HTMLConverter
from markupsafe import Markup

from pytest_log_html.context import LogRecord, RuntimeLogTree, current_test_phase
from pytest_log_html.exceptions import ContextNotFoundError

ansi_converter = Ansi2HTMLConverter(inline=True)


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


def format_log_record(log_record: logging.LogRecord, formatter: logging.Formatter) -> LogRecord:
    formatted_log = formatter.format(log_record)
    html_formatted_log = _ansi_to_html(formatted_log)
    return LogRecord(message=html_formatted_log, level=log_record.levelno)


def _ansi_to_html(text: str) -> Markup:
    return Markup(ansi_converter.convert(text, full=False))  # noqa: S704
