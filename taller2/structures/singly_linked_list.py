from __future__ import annotations

from typing import Iterator, Optional

from models.pipeline_stage import PipelineStage


class StageNode:
    def __init__(self, stage: PipelineStage) -> None:
        self.stage = stage
        self.next: Optional[StageNode] = None


class PipelineStageList:
    def __init__(self) -> None:
        self.head: Optional[StageNode] = None
        self.tail: Optional[StageNode] = None
        self.size = 0

    def append(self, stage: PipelineStage) -> None:
        new_node = StageNode(stage)
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            assert self.tail is not None
            self.tail.next = new_node
            self.tail = new_node
        self.size += 1

    def get_first(self) -> Optional[StageNode]:
        return self.head

    def find_by_name(self, stage_name: str) -> Optional[StageNode]:
        current = self.head
        while current:
            if current.stage.name == stage_name:
                return current
            current = current.next
        return None

    def next_of(self, stage_name: str) -> Optional[PipelineStage]:
        stage_node = self.find_by_name(stage_name)
        if stage_node and stage_node.next:
            return stage_node.next.stage
        return None

    def names(self) -> list[str]:
        return [node.stage.name for node in self]

    def __iter__(self) -> Iterator[StageNode]:
        current = self.head
        while current:
            yield current
            current = current.next

    def __len__(self) -> int:
        return self.size
