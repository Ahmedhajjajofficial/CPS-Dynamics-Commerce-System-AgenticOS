"""Concurrent in-process orchestration runtime."""
import asyncio
import logging
import os
import time
from uuid import uuid4
from .agents import AnalystAgent, PlannerAgent, ValidatorAgent, Agent
from .events import EventBus
from .memory import SQLiteMemory
from .models import AgentResult, Event, RunRecord, RuntimeMetadata
from .registry import AgentRegistry

log = logging.getLogger(__name__)

class Orchestrator:
    def __init__(self, db_path: str | None = None, timeout_seconds: float = 20.0) -> None:
        self.registry = AgentRegistry()
        for agent in (PlannerAgent(), AnalystAgent(), ValidatorAgent()):
            self.registry.register(agent)
        self.memory = SQLiteMemory(db_path or os.getenv("BUMBLE_DB_PATH", "./.bumble/bumble.db"))
        self.events = EventBus()
        self.timeout_seconds = timeout_seconds

    async def run(self, task: str, metadata: RuntimeMetadata | None = None) -> RunRecord:
        if not task.strip():
            raise ValueError("Task must not be blank")
        meta = metadata or RuntimeMetadata()
        agents = self.registry.select(meta.active_experts)
        trace_id = str(uuid4())
        await self.events.publish(Event(trace_id=trace_id, kind="run.started"))
        semaphore = asyncio.Semaphore(16)

        async def invoke(agent: Agent) -> AgentResult:
            started = time.perf_counter()
            async with semaphore:
                try:
                    output = await asyncio.wait_for(
                        agent.execute(task, meta.context), timeout=self.timeout_seconds)
                    status = "completed"
                except Exception as exc:
                    log.exception("Agent %s failed", agent.identity.agent_id)
                    output, status = f"{type(exc).__name__}: {exc}", "failed"
                return AgentResult(agent_id=agent.identity.agent_id, status=status,
                                   output=output,
                                   duration_ms=round((time.perf_counter()-started)*1000, 3))

        results = await asyncio.gather(*(invoke(agent) for agent in agents))
        successful = [item for item in results if item.status == "completed"]
        status = "completed" if len(successful) == len(results) else (
            "partial" if successful else "failed")
        summary = "\n\n".join(f"[{item.agent_id}] {item.output}" for item in successful)
        if not summary:
            summary = "No agent completed successfully."
        record = RunRecord(trace_id=trace_id, task=task, status=status,
                           results=results, metadata=meta, summary=summary)
        self.memory.save(record)
        await self.events.publish(Event(trace_id=trace_id, kind="run.completed",
                                        payload={"status": status}))
        return record
