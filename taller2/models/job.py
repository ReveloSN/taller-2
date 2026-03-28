from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional


@dataclass
class Job:
    id: str
    name: str
    branch: str
    version: str
    priority: str
    requested_by: str
    status: str = "Pendiente"
    current_stage: Optional[str] = None
    stage_ticks_remaining: int = 0
    completed_stages: list[str] = field(default_factory=list)
    stage_history: list[str] = field(default_factory=list)
    assigned_agent: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    finished_at: Optional[datetime] = None
    failure_reason: Optional[str] = None
    failed_stage: Optional[str] = None
    total_ticks: int = 0

    def assign_to_agent(
        self,
        agent_name: str,
        first_stage_name: str,
        stage_ticks: int,
    ) -> None:
        self.status = "En ejecución"
        self.assigned_agent = agent_name
        self.started_at = self.started_at or datetime.now()
        self.current_stage = first_stage_name
        self.stage_ticks_remaining = stage_ticks
        if not self.stage_history:
            self.stage_history.append(first_stage_name)

    def move_to_stage(self, stage_name: str, stage_ticks: int) -> None:
        self.current_stage = stage_name
        self.stage_ticks_remaining = stage_ticks
        self.stage_history.append(stage_name)

    def consume_tick(self) -> None:
        if self.stage_ticks_remaining > 0:
            self.stage_ticks_remaining -= 1
        self.total_ticks += 1

    def complete_current_stage(self) -> None:
        if self.current_stage and self.current_stage not in self.completed_stages:
            self.completed_stages.append(self.current_stage)

    def mark_failed(self, reason: str) -> None:
        self.status = "Fallido"
        self.failure_reason = reason
        self.failed_stage = self.current_stage
        self.finished_at = datetime.now()
        self.current_stage = None
        self.stage_ticks_remaining = 0

    def mark_deployed(self) -> None:
        self.status = "Desplegado"
        self.finished_at = datetime.now()
        self.current_stage = None
        self.stage_ticks_remaining = 0
