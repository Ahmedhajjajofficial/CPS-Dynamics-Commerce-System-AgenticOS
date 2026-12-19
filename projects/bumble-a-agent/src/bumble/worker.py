"""Redis Streams worker process; run one or more instances on separate hosts."""
from __future__ import annotations

import asyncio
import logging
import os
import socket
from typing import Any
from uuid import uuid4

from bumble.distributed import RedisStreamQueue
from bumble.models import RuntimeMetadata
from bumble.runtime import Orchestrator

log = logging.getLogger("bumble.worker")


async def process_message(
    queue: RedisStreamQueue,
    runtime: Orchestrator,
    message_id: str,
    task: dict[str, Any],
) -> dict[str, str]:
    task_id = str(task.get("task_id", "unknown"))
    await queue.redis.hset(f"bumble:task-status:{task_id}", mapping={"status": "running"})
    try:
        if task.get("kind") != "run":
            raise ValueError(f"Unsupported task kind: {task.get('kind')}")
        metadata = RuntimeMetadata.model_validate(task.get("metadata", {}))
        record = await runtime.run(task["task"], metadata)
        result = {
            "task_id": task_id,
            "trace_id": record.trace_id,
            "status": record.status,
            "summary": record.summary[:8000],
        }
        await queue.redis.hset(f"bumble:task-status:{task_id}", mapping=result)
        await queue.redis.expire(f"bumble:task-status:{task_id}", 604800)
        await queue.redis.xadd(f"{queue.stream}:results", result)
        await queue.acknowledge(message_id)
        return result
    except Exception as exc:
        await queue.redis.hset(f"bumble:task-status:{task_id}", mapping={
            "status": "failed", "error": f"{type(exc).__name__}: {exc}"[:2000]
        })
        await queue.redis.expire(f"bumble:task-status:{task_id}", 604800)
        # Leave failed messages pending for a later consumer reclaim.
        log.exception("Task %s failed; message %s remains pending", task_id, message_id)
        return {"task_id": task_id, "status": "failed"}


async def run_worker() -> None:
    url = os.getenv("BUMBLE_REDIS_URL")
    if not url:
        raise RuntimeError("BUMBLE_REDIS_URL must point to the shared Redis service")
    queue = RedisStreamQueue(url)
    runtime = Orchestrator()
    consumer = f"{socket.gethostname()}-{os.getpid()}-{uuid4().hex[:8]}"
    await queue.ensure_group()
    log.info("Bumble worker %s listening on %s", consumer, queue.stream)
    try:
        while True:
            messages = await queue.consume(consumer=consumer, block_ms=5000)
            for message_id, task in messages:
                await process_message(queue, runtime, message_id, task)
    finally:
        await queue.close()


def main() -> None:
    logging.basicConfig(level=os.getenv("BUMBLE_LOG_LEVEL", "INFO"))
    asyncio.run(run_worker())


if __name__ == "__main__":
    main()
