"""Redis Streams queue primitives for multi-process/multi-host deployments."""
from __future__ import annotations

import json
import os
import socket
from typing import Any


class RedisStreamQueue:
    def __init__(self, url: str, stream: str = "bumble:tasks", group: str = "bumble-workers") -> None:
        try:
            from redis.asyncio import Redis
        except ImportError as exc:
            raise RuntimeError("Install the 'redis' optional dependency") from exc
        self.redis = Redis.from_url(url, decode_responses=True)
        self.stream, self.group = stream, group

    async def ensure_group(self) -> None:
        from redis.exceptions import ResponseError
        try:
            await self.redis.xgroup_create(self.stream, self.group, id="0", mkstream=True)
        except ResponseError as exc:
            if "BUSYGROUP" not in str(exc):
                raise

    async def enqueue(self, task: dict[str, Any]) -> str:
        if "task_id" not in task or "kind" not in task:
            raise ValueError("task requires task_id and kind")
        return await self.redis.xadd(self.stream, {"payload": json.dumps(task)})

    async def consume(
        self,
        consumer: str | None = None,
        block_ms: int = 5000,
        min_idle_ms: int = 60000,
    ) -> list[tuple[str, dict[str, Any]]]:
        await self.ensure_group()
        name = consumer or f"{socket.gethostname()}-{os.getpid()}"
        # Reclaim messages abandoned by workers that crashed or disconnected.
        reclaimed = await self.redis.xautoclaim(
            self.stream, self.group, name, min_idle_time=min_idle_ms, start_id="0-0", count=10
        )
        pending = reclaimed[1] if len(reclaimed) > 1 else []
        if pending:
            return [(message_id, json.loads(fields["payload"])) for message_id, fields in pending]
        batches = await self.redis.xreadgroup(
            self.group, name, {self.stream: ">"}, count=10, block=block_ms
        )
        return [
            (message_id, json.loads(fields["payload"]))
            for _, messages in batches
            for message_id, fields in messages
        ]

    async def acknowledge(self, message_id: str) -> int:
        return int(await self.redis.xack(self.stream, self.group, message_id))

    async def close(self) -> None:
        await self.redis.aclose()
