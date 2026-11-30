from dataclasses import dataclass

from pytest_log_html.results.test_case.model import When


@dataclass
class Step:
    id: int
    name: str
    parent_id: int | None = None


@dataclass
class CurrentTestPhase:
    nodeid: str
    when: When
    step: Step | None = None

    @property
    def id(self) -> str:
        return f"{self.nodeid}::{self.when}"
