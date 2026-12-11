import logging
from dataclasses import dataclass

from ansi2html import Ansi2HTMLConverter
from markupsafe import Markup

from pytest_log_html.context import CurrentTestPhase

ansi_converter = Ansi2HTMLConverter(inline=True)


@dataclass
class PytestLogHtmlLogRecord:
    phase: CurrentTestPhase
    log: logging.LogRecord


@dataclass
class FormattedLogRecord:
    phase: CurrentTestPhase
    log: str


def format_log_record(log_record: PytestLogHtmlLogRecord, formatter: logging.Formatter) -> FormattedLogRecord:
    formatted_log = formatter.format(log_record.log)
    html_formatted_log = _ansi_to_html(formatted_log)
    return FormattedLogRecord(phase=log_record.phase, log=html_formatted_log)


def _ansi_to_html(text: str) -> Markup:
    return Markup(ansi_converter.convert(text, full=False))
