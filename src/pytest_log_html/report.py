# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
import time
from collections.abc import Callable, Coroutine, Iterator
from contextlib import contextmanager
from functools import wraps
from typing import Any, ParamSpec, TypeVar

from pytest_log_html.context import RuntimeLogTree, Step, Timing, current_test_phase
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
    parent_test_phase = current_test_phase.get()
    if parent_test_phase is None:
        msg = "No current test phase set in context."
        raise ContextNotFoundError(msg)
    root = parent_test_phase if isinstance(parent_test_phase, RuntimeLogTree) else parent_test_phase.root
    name = function.__name__
    step_id = next(STEP_ID)
    new_step = Step(id=step_id, name=name, timing=timing, root=root)
    parent_test_phase.records.append(new_step)
    current_test_phase.set(new_step)
    yield
    new_step.timing.end = time.time()
    current_test_phase.set(parent_test_phase)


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
