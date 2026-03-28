from __future__ import annotations

from typing import Optional

from models.deployment import DeploymentRecord
from models.job import Job
from services.log_service import LogService
from services.pipeline_service import PipelineService
from structures.deployment_stack import DeploymentStack
from structures.fixed_agent_array import FixedAgentArray
from structures.job_queue import JobQueue


class CICDSimulator:
    def __init__(
        self,
        agents: FixedAgentArray,
        job_queue: JobQueue,
        deployment_stack: DeploymentStack,
        pipeline_service: PipelineService,
        logs: LogService,
    ) -> None:
        self.agents = agents
        self.job_queue = job_queue
        self.deployment_stack = deployment_stack
        self.pipeline_service = pipeline_service
        self.logs = logs
        self.jobs: dict[str, Job] = {}
        self.job_order: list[str] = []
        self.rollback_history: list[DeploymentRecord] = []
        self.running = False
        self.tick_count = 0

    def set_running(self, running: bool) -> None:
        self.running = running

    def set_stability_factor(self, factor: float) -> None:
        self.pipeline_service.set_stability_factor(factor)

    def add_job(
        self,
        name: str,
        branch: str,
        version: str,
        priority: str,
        requested_by: str,
    ) -> Job:
        job_id = f"JOB-{len(self.job_order) + 1:03d}"
        new_job = Job(
            id=job_id,
            name=name,
            branch=branch,
            version=version,
            priority=priority,
            requested_by=requested_by,
        )
        self.jobs[new_job.id] = new_job
        self.job_order.append(new_job.id)
        self.job_queue.enqueue(new_job)
        self.logs.add(
            level="INFO",
            source="Queue",
            message=(
                f"{new_job.id} ingresó a la cola FIFO para {new_job.branch} "
                f"con versión {new_job.version}."
            ),
            status="Pendiente",
            related_job_id=new_job.id,
        )
        return new_job

    def seed_demo_data(self) -> None:
        if self.job_order:
            return

        self.deployment_stack.push(
            DeploymentRecord(
                version="v1.0.0",
                branch="main",
                deployed_by_job_id="BOOTSTRAP-001",
            )
        )
        self.deployment_stack.push(
            DeploymentRecord(
                version="v1.0.1",
                branch="main",
                deployed_by_job_id="BOOTSTRAP-002",
            )
        )
        self.logs.add(
            level="SUCCESS",
            source="Bootstrap",
            message="Producción inicial cargada con versiones v1.0.0 y v1.0.1.",
            status="Desplegado",
        )

        self.add_job(
            name="Frontend dashboard",
            branch="feature/ui-observability",
            version="v1.1.0",
            priority="Alta",
            requested_by="Ana",
        )
        self.add_job(
            name="Hotfix pagos",
            branch="hotfix/payment-timeout",
            version="v1.0.2",
            priority="Alta",
            requested_by="Luis",
        )
        self.add_job(
            name="Refactor auth",
            branch="feature/auth-cleanup",
            version="v1.2.0-beta",
            priority="Media",
            requested_by="Sara",
        )
        self.logs.add(
            level="INFO",
            source="Bootstrap",
            message="Escenario demo precargado con 3 jobs en espera.",
            status="Pendiente",
        )

    def has_pending_work(self) -> bool:
        return (not self.job_queue.is_empty()) or any(not agent.is_free for agent in self.agents)

    def get_job(self, job_id: Optional[str]) -> Optional[Job]:
        if not job_id:
            return None
        return self.jobs.get(job_id)

    def get_all_jobs(self) -> list[Job]:
        return [self.jobs[job_id] for job_id in reversed(self.job_order)]

    def get_queue_jobs(self) -> list[Job]:
        return self.job_queue.to_list()

    def get_running_jobs(self) -> list[Job]:
        running_jobs: list[Job] = []
        for agent in self.agents:
            if agent.current_job_id:
                job = self.jobs.get(agent.current_job_id)
                if job:
                    running_jobs.append(job)
        return running_jobs

    def get_current_deployment(self) -> Optional[DeploymentRecord]:
        return self.deployment_stack.peek()

    def get_deployments(self) -> list[DeploymentRecord]:
        return self.deployment_stack.to_list()

    def process_tick(self) -> None:
        self.tick_count += 1
        self.logs.add(
            level="INFO",
            source="Scheduler",
            message=f"Tick {self.tick_count}: revisión de agentes y stages.",
            status="Sistema",
        )
        self._assign_jobs_to_free_agents()
        self._advance_running_jobs()

        if self.running and not self.has_pending_work():
            self.running = False
            self.logs.add(
                level="SUCCESS",
                source="Scheduler",
                message="No quedan jobs pendientes. La simulación se pausó automáticamente.",
                status="Sistema",
            )

    def rollback_emergency(self) -> bool:
        if len(self.deployment_stack) < 2:
            self.logs.add(
                level="WARN",
                source="Rollback",
                message="No hay suficientes versiones en la stack para restaurar una anterior.",
                status="Rollback",
            )
            return False

        current_version = self.deployment_stack.pop()
        previous_version = self.deployment_stack.peek()

        if current_version:
            current_version.status = "Revertida"
            self.rollback_history.append(current_version)

        restored_version = previous_version.version if previous_version else "desconocida"
        removed_version = current_version.version if current_version else "desconocida"
        self.logs.add(
            level="WARN",
            source="Rollback",
            message=(
                f"Rollback de emergencia ejecutado: se retiró {removed_version} "
                f"y se restauró {restored_version}."
            ),
            status="Rollback",
        )
        return True

    def _assign_jobs_to_free_agents(self) -> None:
        first_stage = self.pipeline_service.get_first_stage()
        if first_stage is None:
            return

        for agent in self.agents:
            if agent.is_free and not self.job_queue.is_empty():
                job = self.job_queue.dequeue()
                if job is None:
                    continue

                agent.assign_job(job.id, job.name)
                job.assign_to_agent(
                    agent_name=agent.name,
                    first_stage_name=first_stage.name,
                    stage_ticks=first_stage.duration_ticks,
                )
                self.logs.add(
                    level="INFO",
                    source=agent.name,
                    message=(
                        f"{job.id} salió de la cola FIFO y comenzó en {first_stage.name} "
                        f"sobre el agente {agent.name}."
                    ),
                    status="En ejecución",
                    related_job_id=job.id,
                )

    def _advance_running_jobs(self) -> None:
        for agent in self.agents:
            if agent.is_free or not agent.current_job_id:
                continue

            job = self.jobs[agent.current_job_id]
            active_stage = job.current_stage
            if not active_stage:
                continue

            agent.register_tick()
            job.consume_tick()

            if job.stage_ticks_remaining > 0:
                self.logs.add(
                    level="INFO",
                    source=agent.name,
                    message=(
                        f"{job.id} sigue en {active_stage}. "
                        f"Ticks restantes: {job.stage_ticks_remaining}."
                    ),
                    status="En ejecución",
                    related_job_id=job.id,
                )
                continue

            self._resolve_stage(agent, job, active_stage)

    def _resolve_stage(self, agent, job: Job, stage_name: str) -> None:
        stage = self.pipeline_service.get_stage(stage_name)
        if stage is None:
            job.mark_failed("Stage no encontrado en la lista enlazada.")
            agent.complete_job(success=False)
            self.logs.add(
                level="ERROR",
                source="Pipeline",
                message=f"{job.id} no encontró el stage {stage_name} y se abortó.",
                status="Fallo",
                related_job_id=job.id,
            )
            agent.release()
            return

        stage_success = self.pipeline_service.evaluate_stage(job, stage)
        if not stage_success:
            job.mark_failed(f"El stage {stage_name} falló.")
            agent.complete_job(success=False)
            self.logs.add(
                level="ERROR",
                source=stage_name,
                message=f"{job.id} falló en {stage_name} dentro de {agent.name}.",
                status="Fallo",
                related_job_id=job.id,
            )
            agent.release()
            return

        job.complete_current_stage()
        self.logs.add(
            level="SUCCESS",
            source=stage_name,
            message=f"{job.id} completó correctamente el stage {stage_name}.",
            status="Éxito",
            related_job_id=job.id,
        )

        next_stage = self.pipeline_service.get_next_stage(stage_name)
        if next_stage:
            job.move_to_stage(next_stage.name, next_stage.duration_ticks)
            self.logs.add(
                level="INFO",
                source="Pipeline",
                message=f"{job.id} avanzó al siguiente nodo: {next_stage.name}.",
                status="En ejecución",
                related_job_id=job.id,
            )
            return

        self._finish_deployment(agent, job)

    def _finish_deployment(self, agent, job: Job) -> None:
        job.mark_deployed()
        deployment_record = DeploymentRecord(
            version=job.version,
            branch=job.branch,
            deployed_by_job_id=job.id,
        )
        self.deployment_stack.push(deployment_record)
        agent.complete_job(success=True)
        self.logs.add(
            level="SUCCESS",
            source="Producción",
            message=(
                f"{job.id} desplegó la versión {job.version} en producción "
                f"desde la rama {job.branch}."
            ),
            status="Desplegado",
            related_job_id=job.id,
        )
        agent.release()
