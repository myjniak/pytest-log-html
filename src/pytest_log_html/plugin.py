# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
from collections.abc import Iterator

import pytest

from ._internal.report import ReportPlugin
from .context import RuntimeLogTree, current_test_phase


def pytest_addoption(parser: pytest.Parser) -> None:
    group = parser.getgroup("pytest-log-html")
    group.addoption(
        "--html",
        action="store",
        dest="html_path",
        metavar="path",
        default=None,
        help="Create html report file at given path.",
    )


def pytest_sessionstart(session: pytest.Session) -> None:
    config = session.config
    html_path = config.getoption("html_path")
    if html_path:
        html = ReportPlugin(config, report_path=html_path)
        config.pluginmanager.register(html)


def pytest_unconfigure(config: pytest.Config) -> None:
    html_path = config.pluginmanager.getplugin("html_path")
    if html_path:
        config.pluginmanager.unregister(html_path)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_setup(item: pytest.Item) -> Iterator[None]:
    """Register info about the current test case in the context variable."""
    token = current_test_phase.set(RuntimeLogTree(nodeid=item.nodeid, when="setup"))
    try:
        yield
    finally:
        current_test_phase.reset(token)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item: pytest.Item) -> Iterator[None]:
    """Register info about the current test case in the context variable."""
    token = current_test_phase.set(RuntimeLogTree(nodeid=item.nodeid, when="call"))
    try:
        yield
    finally:
        current_test_phase.reset(token)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item: pytest.Item) -> Iterator[None]:
    """Register info about the current test case in the context variable."""
    token = current_test_phase.set(RuntimeLogTree(nodeid=item.nodeid, when="teardown"))
    try:
        yield
    finally:
        current_test_phase.reset(token)
