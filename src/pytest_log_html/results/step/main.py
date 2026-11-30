import copy
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from functools import wraps
from typing import Any, TypeVar

from pytest_log_html.context import current_test_phase
from pytest_log_html.exceptions import ContextNotFoundError
from pytest_log_html.results.step.model import Step, CurrentTestPhase

F = TypeVar("F", bound=Callable[..., Any])

def id_generator() -> Iterator[int]:
    """Generate a unique step ID based on the current process ID and a counter."""
    counter = 0
    while True:
        yield counter
        counter += 1

STEP_ID = id_generator()


@contextmanager
def _capture(function: F) -> Iterator[None]:
    previous_test_phase = current_test_phase.get()
    test_phase = copy.copy(previous_test_phase)
    if not isinstance(test_phase, CurrentTestPhase):
        raise ContextNotFoundError("No current test phase set in context.")
    name = function.__name__
    step_id = next(STEP_ID)
    if test_phase.step is None:
        step = Step(id=step_id, name=name)
    else:
        step = Step(id=step_id, name=name, parent_id=test_phase.step.id)
    test_phase.step = step
    current_test_phase.set(test_phase)
    yield
    current_test_phase.set(previous_test_phase)


def async_report_step(function: F) -> F:
    """Capture an async function's output in a dedicated section of the HTML report."""
    @wraps(function)
    async def wrapper(*args: Any, **kwargs: Any) -> Any:
        with _capture(function):
            return await function(*args, **kwargs)
    return wrapper


def report_step(function: F) -> F:
    """Capture a function's output in a dedicated section of the HTML report."""
    @wraps(function)
    def wrapper(*args: Any, **kwargs: Any) -> Any:
        with _capture(function):
            return function(*args, **kwargs)
    return wrapper
