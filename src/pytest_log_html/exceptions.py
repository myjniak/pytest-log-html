# Copyright (c) 2026 Michał Szajkowski
# SPDX-License-Identifier: MIT
class PytestLogHtmlError(Exception):
    """Generic exception type for pytest-log-html."""


class ContextNotFoundError(PytestLogHtmlError):
    """When a context variable is not found in the current context."""


class ReportBuildError(PytestLogHtmlError):
    """When collected logs are corrupted or pytest-log-html cannot build the logs tree."""
