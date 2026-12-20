# pytest-log-html
Simple. Clean. No bells and whistles. Just an intuitive pytest html report.

## How to run
```commandline
pytest --html log.html --log-level DEBUG tests/
```

## Splitting logs into steps

```python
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
```

## Preview

![img](https://raw.githubusercontent.com/myjniak/pytest-log-html/refs/heads/main/doc/preview.gif)

## ToDo list

1. Support logging screenshots?
2. Filter by log level
3. Filter by test status
4. Collapse/Unwind all
5. Test doc
6. Custom log levels
