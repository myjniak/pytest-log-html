# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
import logging

from ansi2html import Ansi2HTMLConverter
from markupsafe import Markup

from pytest_log_html.context import LogRecord

ansi_converter = Ansi2HTMLConverter(inline=True)


def format_log_record(log_record: logging.LogRecord, formatter: logging.Formatter) -> LogRecord:
    formatted_log = formatter.format(log_record)
    html_formatted_log = _ansi_to_html(formatted_log)
    return LogRecord(message=html_formatted_log, level=log_record.levelno)


def _ansi_to_html(text: str) -> Markup:
    return Markup(ansi_converter.convert(text, full=False))  # noqa: S704
