from dataclasses import dataclass, field
from typing import Optional


@dataclass
class AgentMetrics:
    processed_jobs: int = 0
    successful_jobs: int = 0
    failed_jobs: int = 0
    total_ticks: int = 0


@dataclass
class ExecutionAgent:
    name: str
    status: str = "Libre"
    current_job_id: Optional[str] = None
    current_job_name: Optional[str] = None
    metrics: AgentMetrics = field(default_factory=AgentMetrics)

    @property
    def is_free(self) -> bool:
        return self.status == "Libre"

    def assign_job(self, job_id: str, job_name: str) -> None:
        self.status = "Ocupado"
        self.current_job_id = job_id
        self.current_job_name = job_name

    def register_tick(self) -> None:
        self.metrics.total_ticks += 1

    def complete_job(self, success: bool) -> None:
        self.metrics.processed_jobs += 1
        if success:
            self.metrics.successful_jobs += 1
        else:
            self.metrics.failed_jobs += 1

    def release(self) -> None:
        self.status = "Libre"
        self.current_job_id = None
        self.current_job_name = None
