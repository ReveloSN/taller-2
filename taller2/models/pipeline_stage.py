from dataclasses import dataclass


@dataclass(frozen=True)
class PipelineStage:
    name: str
    success_rate: float
    duration_ticks: int
