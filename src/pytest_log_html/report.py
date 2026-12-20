import copy
import time
from collections.abc import Callable, Coroutine, Iterator
from contextlib import contextmanager
from functools import wraps
from typing import Any, ParamSpec, TypeVar

from pytest_log_html.context import CurrentTestPhase, Step, Timing, current_test_phase
from pytest_log_html.exceptions import ContextNotFoundError

P = ParamSpec("P")
R = TypeVar("R")


def _id_generator() -> Iterator[int]:
    """Generate a unique step ID based on the current process ID and a counter."""
    counter = 0
    while True:
        yield counter
        counter += 1


STEP_ID = _id_generator()


@contextmanager
def _capture(function: Callable[..., Any]) -> Iterator[None]:
    start = time.time()
    timing = Timing(start=start, end=start)
    previous_test_phase = current_test_phase.get()
    test_phase = copy.copy(previous_test_phase)
    if not isinstance(test_phase, CurrentTestPhase):
        raise ContextNotFoundError("No current test phase set in context.")
    name = function.__name__
    step_id = next(STEP_ID)
    if test_phase.step is None:
        report_step = Step(id=step_id, name=name, timing=timing)
    else:
        report_step = Step(id=step_id, name=name, parent_id=test_phase.step.id, timing=timing)
    test_phase.step = report_step
    current_test_phase.set(test_phase)
    yield
    test_phase.step.timing.end = time.time()
    current_test_phase.set(previous_test_phase)


def async_step(
    function: Callable[P, Coroutine[Any, Any, R]],
) -> Callable[P, Coroutine[Any, Any, R]]:
    """Capture an async function's output in a dedicated section of the HTML report."""

    @wraps(function)
    async def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        with _capture(function):
            return await function(*args, **kwargs)

    return wrapper


def step(function: Callable[P, R]) -> Callable[P, R]:
    """Capture a function's output in a dedicated section of the HTML report."""

    @wraps(function)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        with _capture(function):
            return function(*args, **kwargs)

    return wrapper
