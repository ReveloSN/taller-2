from __future__ import annotations

from typing import Optional

from models.deployment import DeploymentRecord


class StackNode:
    def __init__(self, value: DeploymentRecord) -> None:
        self.value = value
        self.next: Optional[StackNode] = None


class DeploymentStack:
    def __init__(self) -> None:
        self.top: Optional[StackNode] = None
        self.size = 0

    def push(self, record: DeploymentRecord) -> None:
        new_node = StackNode(record)
        new_node.next = self.top
        self.top = new_node
        self.size += 1

    def pop(self) -> Optional[DeploymentRecord]:
        if self.top is None:
            return None

        removed_node = self.top
        self.top = removed_node.next
        self.size -= 1
        return removed_node.value

    def peek(self) -> Optional[DeploymentRecord]:
        return self.top.value if self.top else None

    def is_empty(self) -> bool:
        return self.top is None

    def to_list(self) -> list[DeploymentRecord]:
        values: list[DeploymentRecord] = []
        current = self.top
        while current:
            values.append(current.value)
            current = current.next
        return values

    def __len__(self) -> int:
        return self.size
