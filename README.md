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

```

## Preview

![img](https://raw.githubusercontent.com/myjniak/pytest-log-html/refs/heads/main/doc/preview.gif)

## ToDo list

1. Timestamps in logs
2. Support logging screenshots?
3. Filter by log level
4. Filter by test status
5. Collapse/Unwind all
6. Test doc
7. Custom log levels
