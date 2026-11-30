import logging
from pytest import fixture

from pytest_log_html.results.step.main import report_step


logger = logging.getLogger(__name__)

@fixture
def setup_teardown():
    print("dupa")
    yield
    print("terdałn")
    raise ValueError("duopa")


@report_step
def do_something():
    print("doing something")
    logger.info("logging something")
    do_something_nested()
    logger.info("After nested something")


@report_step
def do_something_nested():
    print("doing something nested")
    logger.info("logging something nested")


def test_import(setup_teardown):
    print("oesu")
    logger.info("Before doing something")
    do_something()
    logger.info("After doing something")
    from pytest_log_html.plugin import pytest_addoption
    print(pytest_addoption)