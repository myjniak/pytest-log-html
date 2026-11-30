from contextvars import ContextVar

from pytest_log_html.results.step.model import CurrentTestPhase

current_test_phase: ContextVar[CurrentTestPhase | None] = ContextVar(
    "pytest_log_html_current_test_phase",
    default=None,
)
