from __future__ import annotations

from dataclasses import dataclass, field

from .record import FormattedLogRecord


@dataclass
class LogsNode:
    id: int
    name: str
    records: list[str | LogsNode] = field(default_factory=list)


def build_logs_trees(logs: list[FormattedLogRecord]) -> dict[str, LogsNode]:
    logs_grouped = _group_logs_by_phase(logs)
    return {phase: _build_log_tree(logs) for phase, logs in logs_grouped.items()}


def _build_log_tree(logs: list[FormattedLogRecord]) -> LogsNode:
    tree = _LogsTree()
    tree.orphans = logs
    tree.build_tree()
    return tree.root


def _group_logs_by_phase(logs: list[FormattedLogRecord]) -> dict[str, list[FormattedLogRecord]]:
    logs_grouped: dict[str, list[FormattedLogRecord]] = {}
    for log in logs:
        logs_grouped.setdefault(log.phase.id, []).append(log)
    return logs_grouped


class _LogsTree:
    def __init__(self) -> None:
        self.root = LogsNode(id=-1, name="Logs")
        self.orphans: list[FormattedLogRecord] = []

    def _find_node(self, id_: int) -> LogsNode | None:
        """Recursively search for a node with the given ID."""

        def _search(node: LogsNode) -> LogsNode | None:
            for record in node.records:
                if isinstance(record, LogsNode):
                    if record.id == id_:
                        return record
                    found = _search(record)
                    if found:
                        return found
            return None

        return _search(self.root)

    def add_log(self, log_record: FormattedLogRecord) -> bool:
        if log_record.phase.step is None or log_record.phase.step.id is None:
            self.root.records.append(log_record.log)
            return True
        node = self._find_node(log_record.phase.step.id)
        if node:
            node.records.append(log_record.log)
            return True
        if log_record.phase.step.parent_id is None:
            new_node = LogsNode(id=log_record.phase.step.id, name=log_record.phase.step.name, records=[log_record.log])
            self.root.records.append(new_node)
            return True
        parent_node = self._find_node(log_record.phase.step.parent_id)
        if parent_node:
            new_node = LogsNode(id=log_record.phase.step.id, name=log_record.phase.step.name, records=[log_record.log])
            parent_node.records.append(new_node)
            return True
        return False

    def build_tree(self) -> None:
        while self.orphans:
            unorganized_logs = []
            for log_record in self.orphans:
                if not self.add_log(log_record):
                    unorganized_logs.append(log_record)
            self.orphans = unorganized_logs
