import logging

from pytest_log_html.logging.record import PytestLogHtmlLogRecord
from pytest_log_html.context import current_test_phase
from pytest_log_html.exceptions import ContextNotFoundError
from pytest_log_html.results.step.model import CurrentTestPhase


class StepCaptureFilter(logging.Filter):

    def __init__(self):
        super().__init__()
        self.logs: list[PytestLogHtmlLogRecord] = []

    def filter(self, record: logging.LogRecord) -> bool:
        phase = current_test_phase.get()
        if not isinstance(phase, CurrentTestPhase):
            raise ContextNotFoundError("No current test phase set in context.")
        self.logs.append(PytestLogHtmlLogRecord(phase=phase, log=record))
        return True
