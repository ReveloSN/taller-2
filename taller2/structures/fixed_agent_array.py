from typing import Iterator, Optional

from models.agent import ExecutionAgent


class FixedAgentArray:
    def __init__(self, agents: list[ExecutionAgent]) -> None:
        if len(agents) != 4:
            raise ValueError("El arreglo fijo de agentes debe contener exactamente 4 elementos.")
        self._agents = tuple(agents)

    def find_free_agent(self) -> Optional[ExecutionAgent]:
        for agent in self._agents:
            if agent.is_free:
                return agent
        return None

    def busy_agents(self) -> list[ExecutionAgent]:
        return [agent for agent in self._agents if not agent.is_free]

    def to_list(self) -> list[ExecutionAgent]:
        return list(self._agents)

    def __iter__(self) -> Iterator[ExecutionAgent]:
        return iter(self._agents)

    def __len__(self) -> int:
        return len(self._agents)

    def __getitem__(self, index: int) -> ExecutionAgent:
        return self._agents[index]
