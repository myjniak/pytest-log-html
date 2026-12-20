import logging
from time import sleep

from pytest import fixture

from pytest_log_html import report


logger = logging.getLogger(__name__)

@fixture
def setup_teardown():
    print("setup print")
    yield
    print("teardown print")
    raise ValueError("Aaaaaaa!!!")


@report.step
def main_step():
    logger.info("2")
    nested_step()
    logger.info("5")


@report.step
def nested_step():
    logger.info("3")
    sleep(0.5)
    logger.debug("4")


def test_logging(setup_teardown):
    print("print")
    logger.info("1")
    main_step()
    logger.info("6")
