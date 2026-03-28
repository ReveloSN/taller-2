import random
from typing import Optional

from models.job import Job
from models.pipeline_stage import PipelineStage
from structures.singly_linked_list import PipelineStageList
from utils.constants import DEFAULT_PIPELINE_STAGES


class PipelineService:
    def __init__(self, stages: PipelineStageList, seed: int = 7) -> None:
        self.stages = stages
        self.randomizer = random.Random(seed)
        self.global_stability_factor = 1.0

    @classmethod
    def build_default(cls, seed: int = 7) -> "PipelineService":
        stages = PipelineStageList()
        for stage_name, success_rate, duration_ticks in DEFAULT_PIPELINE_STAGES:
            stages.append(
                PipelineStage(
                    name=stage_name,
                    success_rate=success_rate,
                    duration_ticks=duration_ticks,
                )
            )
        return cls(stages=stages, seed=seed)

    def set_stability_factor(self, factor: float) -> None:
        self.global_stability_factor = factor

    def get_first_stage(self) -> Optional[PipelineStage]:
        first_node = self.stages.get_first()
        return first_node.stage if first_node else None

    def get_stage(self, stage_name: str) -> Optional[PipelineStage]:
        stage_node = self.stages.find_by_name(stage_name)
        return stage_node.stage if stage_node else None

    def get_next_stage(self, stage_name: str) -> Optional[PipelineStage]:
        return self.stages.next_of(stage_name)

    def get_stage_names(self) -> list[str]:
        return self.stages.names()

    def evaluate_stage(self, job: Job, stage: PipelineStage) -> bool:
        adjusted_rate = stage.success_rate * self.global_stability_factor

        if "hotfix" in job.branch.lower():
            adjusted_rate += 0.05

        if stage.name == "Despliegue" and any(
            marker in job.version.lower() for marker in ("alpha", "beta", "rc")
        ):
            adjusted_rate -= 0.15

        if stage.name == "Pruebas Unitarias" and "critical" in job.name.lower():
            adjusted_rate -= 0.08

        if stage.name == "Checkout":
            adjusted_rate = 1.0

        adjusted_rate = min(max(adjusted_rate, 0.05), 1.0)
        return self.randomizer.random() <= adjusted_rate
