"""In-memory agent registry."""
from .agents import Agent

class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, Agent] = {}

    def register(self, agent: Agent) -> None:
        key = agent.identity.agent_id
        if key in self._agents:
            raise ValueError(f"Agent already registered: {key}")
        self._agents[key] = agent

    def get(self, agent_id: str) -> Agent:
        try:
            return self._agents[agent_id]
        except KeyError as exc:
            raise KeyError(f"Unknown agent: {agent_id}") from exc

    def select(self, agent_ids: list[str]) -> list[Agent]:
        return [self.get(agent_id) for agent_id in agent_ids]

    def describe(self) -> list[dict[str, object]]:
        return [
            {"agent_id": a.identity.agent_id, "name": a.identity.name,
             "version": a.identity.version, "capabilities": list(a.identity.capabilities)}
            for a in self._agents.values()
        ]
