"""Validated in-process DAG execution with dependency-aware failure propagation."""
from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Awaitable, Callable, Mapping

NodeFunction = Callable[[Mapping[str, str]], Awaitable[str]]

@dataclass(frozen=True)
class GraphNode:
    node_id: str
    run: NodeFunction
    depends_on: tuple[str, ...] = ()

@dataclass(frozen=True)
class NodeResult:
    node_id: str
    status: str
    output: str

class ExecutionGraph:
    """Runs independent nodes concurrently; failed dependencies block descendants."""

    def __init__(self, max_concurrency: int = 16) -> None:
        if max_concurrency < 1:
            raise ValueError("max_concurrency must be positive")
        self.max_concurrency = max_concurrency
        self._nodes: dict[str, GraphNode] = {}

    def add(self, node: GraphNode) -> None:
        if node.node_id in self._nodes:
            raise ValueError(f"Duplicate graph node: {node.node_id}")
        if node.node_id in node.depends_on:
            raise ValueError(f"Node cannot depend on itself: {node.node_id}")
        self._nodes[node.node_id] = node

    def validate(self) -> None:
        for node in self._nodes.values():
            missing = set(node.depends_on) - self._nodes.keys()
            if missing:
                raise ValueError(f"{node.node_id} has missing dependencies: {sorted(missing)}")
        remaining = {key: set(node.depends_on) for key, node in self._nodes.items()}
        resolved: set[str] = set()
        while remaining:
            ready = {key for key, deps in remaining.items() if deps <= resolved}
            if not ready:
                raise ValueError("Execution graph contains a dependency cycle")
            resolved.update(ready)
            for key in ready:
                remaining.pop(key)

    async def run(self) -> dict[str, NodeResult]:
        self.validate()
        pending = set(self._nodes)
        results: dict[str, NodeResult] = {}
        running: dict[asyncio.Task[str], str] = {}

        while pending or running:
            for node_id in sorted(tuple(pending)):
                node = self._nodes[node_id]
                dep_results = [
                    results[dep] for dep in node.depends_on if dep in results
                ]
                if any(item.status in {"failed", "blocked"} for item in dep_results):
                    results[node_id] = NodeResult(node_id, "blocked", "Dependency failed")
                    pending.remove(node_id)
                elif len(dep_results) == len(node.depends_on):
                    if len(running) >= self.max_concurrency:
                        break
                    snapshot = {dep: results[dep].output for dep in node.depends_on}
                    running[asyncio.create_task(node.run(snapshot))] = node_id
                    pending.remove(node_id)

            if running:
                done, _ = await asyncio.wait(running, return_when=asyncio.FIRST_COMPLETED)
                for task in done:
                    node_id = running.pop(task)
                    try:
                        results[node_id] = NodeResult(node_id, "completed", task.result())
                    except Exception as exc:
                        results[node_id] = NodeResult(
                            node_id, "failed", f"{type(exc).__name__}: {exc}"
                        )
            elif pending:
                raise RuntimeError("Graph scheduler stalled after validation")

        return results
