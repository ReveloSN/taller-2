from models.agent import ExecutionAgent
from services.log_service import LogService
from services.pipeline_service import PipelineService
from services.simulation_service import CICDSimulator
from structures.deployment_stack import DeploymentStack
from structures.fixed_agent_array import FixedAgentArray
from structures.job_queue import JobQueue
from utils.constants import AGENT_NAMES


def create_simulation(seed: int = 21, load_demo_data: bool = True) -> CICDSimulator:
    agents = FixedAgentArray([ExecutionAgent(name=agent_name) for agent_name in AGENT_NAMES])
    simulator = CICDSimulator(
        agents=agents,
        job_queue=JobQueue(),
        deployment_stack=DeploymentStack(),
        pipeline_service=PipelineService.build_default(seed=seed),
        logs=LogService(),
    )
    if load_demo_data:
        simulator.seed_demo_data()
    return simulator
