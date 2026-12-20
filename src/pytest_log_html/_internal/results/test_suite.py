# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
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

    @property
    def start(self) -> float:
        return min([test.start for test in self.tests] or [suite.start for suite in self.suites.values()])

    @property
    def end(self) -> float:
        return max([test.end for test in self.tests] or [suite.end for suite in self.suites.values()])

    @property
    def duration(self) -> float:
        suites_duration = sum([suite.duration for suite in self.suites.values()])
        tests_duration = sum([test.duration for test in self.tests])
        return suites_duration + tests_duration
