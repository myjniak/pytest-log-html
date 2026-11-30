from dataclasses import dataclass, field

from .test_case.model import TestCase
from .test_suite import TestSuite


@dataclass
class TestResults:
    suites: dict[str, TestSuite] = field(default_factory=dict)

    def __len__(self) -> int:
        return sum(len(suite) for suite in self.suites.values())


def build_test_results(results: list[TestCase]) -> TestResults:
    test_results = TestResults()
    for result in results:
        if len(result.suite_path) == 0:
            continue
        master_suite = result.suite_path[0]
        test_suite = test_results.suites.setdefault(master_suite, TestSuite(name=master_suite))
        for subsuite in result.suite_path[1:]:
            test_suite = test_suite.suites.setdefault(subsuite, TestSuite(name=subsuite))
        test_suite.tests.append(result)
    return test_results
