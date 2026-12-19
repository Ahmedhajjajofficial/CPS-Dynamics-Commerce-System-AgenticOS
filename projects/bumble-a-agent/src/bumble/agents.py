"""Agent contracts and deterministic built-in agents."""
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class AgentIdentity:
    agent_id: str
    name: str
    version: str
    capabilities: tuple[str, ...]

class Agent(ABC):
    identity: AgentIdentity

    @abstractmethod
    async def execute(self, task: str, context: dict[str, str]) -> str:
        """Execute one bounded task and return plain text."""

class PlannerAgent(Agent):
    identity = AgentIdentity("planner", "Planner", "1.0.0", ("decomposition",))
    async def execute(self, task: str, context: dict[str, str]) -> str:
        return f"Objective: {task.strip()}\nApproach: analyze, verify, and synthesize."

class AnalystAgent(Agent):
    identity = AgentIdentity("analyst", "Analyst", "1.0.0", ("analysis",))
    async def execute(self, task: str, context: dict[str, str]) -> str:
        scope = context.get("project", "unspecified")
        return f"Analysis scope: {scope}. Task received ({len(task)} characters)."

class ValidatorAgent(Agent):
    identity = AgentIdentity("validator", "Validator", "1.0.0", ("validation",))
    async def execute(self, task: str, context: dict[str, str]) -> str:
        if not task.strip():
            raise ValueError("Task must not be blank")
        return "Input validation passed. External factual claims still require evidence."
