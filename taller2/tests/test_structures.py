import unittest

from models.agent import ExecutionAgent
from models.deployment import DeploymentRecord
from models.job import Job
from models.pipeline_stage import PipelineStage
from structures.deployment_stack import DeploymentStack
from structures.fixed_agent_array import FixedAgentArray
from structures.job_queue import JobQueue
from structures.singly_linked_list import PipelineStageList


class TestDataStructures(unittest.TestCase):
    def test_job_queue_respects_fifo_order(self) -> None:
        queue = JobQueue()
        job_1 = Job("JOB-001", "A", "main", "v1", "Alta", "Ana")
        job_2 = Job("JOB-002", "B", "main", "v2", "Media", "Luis")
        queue.enqueue(job_1)
        queue.enqueue(job_2)

        self.assertEqual(queue.dequeue(), job_1)
        self.assertEqual(queue.dequeue(), job_2)
        self.assertTrue(queue.is_empty())

    def test_deployment_stack_behaves_like_lifo(self) -> None:
        stack = DeploymentStack()
        deployment_1 = DeploymentRecord("v1.0.0", "main", "JOB-001")
        deployment_2 = DeploymentRecord("v1.0.1", "main", "JOB-002")
        stack.push(deployment_1)
        stack.push(deployment_2)

        self.assertEqual(stack.peek(), deployment_2)
        self.assertEqual(stack.pop(), deployment_2)
        self.assertEqual(stack.pop(), deployment_1)
        self.assertTrue(stack.is_empty())

    def test_pipeline_stage_list_links_stages_in_sequence(self) -> None:
        stages = PipelineStageList()
        checkout = PipelineStage("Checkout", 1.0, 1)
        test = PipelineStage("Pruebas Unitarias", 0.8, 2)
        deploy = PipelineStage("Despliegue", 0.9, 1)
        stages.append(checkout)
        stages.append(test)
        stages.append(deploy)

        self.assertEqual(stages.get_first().stage, checkout)
        self.assertEqual(stages.next_of("Checkout"), test)
        self.assertEqual(stages.next_of("Pruebas Unitarias"), deploy)
        self.assertIsNone(stages.next_of("Despliegue"))

    def test_fixed_agent_array_requires_exactly_four_agents(self) -> None:
        agents = [ExecutionAgent(name=f"Agent-{index}") for index in range(4)]
        fixed_array = FixedAgentArray(agents)

        self.assertEqual(len(fixed_array), 4)

        with self.assertRaises(ValueError):
            FixedAgentArray(agents[:3])


if __name__ == "__main__":
    unittest.main()
