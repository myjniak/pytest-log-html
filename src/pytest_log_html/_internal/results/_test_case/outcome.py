# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
from enum import StrEnum

import pytest


class Outcome(StrEnum):
    """Enum for test outcomes."""

    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    XFAILED = "xfailed"
    XPASSED = "xpassed"


def get_outcome(report: pytest.TestReport) -> Outcome:
    if hasattr(report, "wasxfail"):
        if report.outcome in ["passed", "failed"]:
            return Outcome.XPASSED
        if report.outcome == "skipped":
            return Outcome.XFAILED
    return Outcome(report.outcome)
