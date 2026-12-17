import logging
from time import sleep

from pytest import fixture

from pytest_log_html import report


logger = logging.getLogger(__name__)

@fixture
def setup_teardown():
    print("And this is a setup print")
    yield
    print("This is a teardown print")
    raise ValueError("Aaaaaaa!!!")


@report.step
def main_step():
    logger.info("Log INFO from a step")
    nested_step()
    logger.info("Log at the end of a step")


@report.step
def nested_step():
    logger.info("I'll sleep a bit")
    sleep(0.5)
    logger.debug("Yawn, woke up now")


def test_logging(setup_teardown):
    print("I am a print")
    logger.info("Log INFO from test")
    main_step()
    logger.info("End of test")
