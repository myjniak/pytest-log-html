import logging
from pytest import fixture

from pytest_log_html import report


logger = logging.getLogger(__name__)

@fixture
def setup_teardown():
    print("A to jest setup")
    yield
    print("A to jest teardown")
    raise ValueError("wywalam się na ryj!!!")


@report.step
def main_step():
    logger.info("Log INFO ze stepa")
    nested_step()
    logger.info("Log na koniec głównego stepa")


@report.step
def nested_step():
    logger.info("Log INFO z zagnieżdżonego stepa")


def test_logowanko(setup_teardown):
    print("cośtam do konsoli")
    logger.info("Log INFO z testu")
    main_step()
    logger.info("Na koniec testu")
