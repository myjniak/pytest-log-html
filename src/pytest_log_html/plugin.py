import pytest

from pytest_log_html.report import ReportPlugin
from .context import current_test_phase, CurrentTestPhase
from .results.step.model import Step


def pytest_addoption(parser: pytest.Parser):
    group = parser.getgroup("pytest-log-html")
    group.addoption(
        "--html",
        action="store",
        dest="html_path",
        metavar="path",
        default=None,
        help="Create html report file at given path.",
    )


def pytest_sessionstart(session: pytest.Session):
    config = session.config
    html_path = config.getoption("html_path")
    if html_path:
        html = ReportPlugin(config, report_path=html_path)
        config.pluginmanager.register(html)


def pytest_unconfigure(config: pytest.Config):
    html_path = config.pluginmanager.getplugin("html_path")
    if html_path:
        config.pluginmanager.unregister(html_path)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_setup(item: pytest.Item):
    """Register info about the current test case in the context variable."""
    token = current_test_phase.set(CurrentTestPhase(nodeid=item.nodeid, when="setup"))
    try:
        yield
    finally:
        current_test_phase.reset(token)

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_call(item: pytest.Item):
    """Register info about the current test case in the context variable."""
    token = current_test_phase.set(CurrentTestPhase(nodeid=item.nodeid, when="call"))
    try:
        yield
    finally:
        current_test_phase.reset(token)

@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_teardown(item: pytest.Item, nextitem: pytest.Item | None):
    """Register info about the current test case in the context variable."""
    token = current_test_phase.set(CurrentTestPhase(nodeid=item.nodeid, when="teardown"))
    try:
        yield
    finally:
        current_test_phase.reset(token)