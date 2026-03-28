from __future__ import annotations

from typing import Optional

from models.job import Job


class QueueNode:
    def __init__(self, value: Job) -> None:
        self.value = value
        self.next: Optional[QueueNode] = None


class JobQueue:
    def __init__(self) -> None:
        self.front: Optional[QueueNode] = None
        self.rear: Optional[QueueNode] = None
        self.size = 0

    def enqueue(self, job: Job) -> None:
        new_node = QueueNode(job)
        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self.size += 1

    def dequeue(self) -> Optional[Job]:
        if self.front is None:
            return None

        removed_node = self.front
        self.front = removed_node.next
        if self.front is None:
            self.rear = None
        self.size -= 1
        return removed_node.value

    def peek(self) -> Optional[Job]:
        return self.front.value if self.front else None

    def is_empty(self) -> bool:
        return self.front is None

    def to_list(self) -> list[Job]:
        jobs: list[Job] = []
        current = self.front
        while current:
            jobs.append(current.value)
            current = current.next
        return jobs

    def __len__(self) -> int:
        return self.size
