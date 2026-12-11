from dataclasses import dataclass, field

from ._test_case import TestCase
from ._test_case.outcome import Outcome


@dataclass
class TestSuite:
    name: str
    suites: dict[str, "TestSuite"] = field(default_factory=dict)
    tests: list[TestCase] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.tests) + sum(len(suite) for suite in self.suites.values())

    @property
    def outcome(self) -> Outcome:
        outcomes = [test.outcome for test in self.tests] + [suite.outcome for suite in self.suites.values()]
        if Outcome.FAILED in outcomes:
            return Outcome.FAILED
        return Outcome.PASSED
