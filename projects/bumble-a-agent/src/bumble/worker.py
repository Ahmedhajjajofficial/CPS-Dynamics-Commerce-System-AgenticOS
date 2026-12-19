"""Redis Streams worker process; run one or more instances on separate hosts."""
from __future__ import annotations

import asyncio
import logging
import os
import socket
from uuid import uuid4

from bumble.distributed import RedisStreamQueue
from bumble.models import RuntimeMetadata
from bumble.runtime import Orchestrator

log = logging.getLogger("bumble.worker")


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
                try:
                    if task.get("kind") != "run":
                        raise ValueError(f"Unsupported task kind: {task.get('kind')}")
                    metadata = RuntimeMetadata.model_validate(task.get("metadata", {}))
                    record = await runtime.run(task["task"], metadata)
                    await queue.redis.xadd(f"{queue.stream}:results", {
                        "task_id": task["task_id"],
                        "trace_id": record.trace_id,
                        "status": record.status,
                        "summary": record.summary[:8000],
                    })
                    await queue.acknowledge(message_id)
                except Exception:
                    # Leave failed messages pending for a later consumer reclaim.
                    log.exception("Task %s failed; message %s remains pending", task.get("task_id"), message_id)
    finally:
        await queue.close()


def main() -> None:
    logging.basicConfig(level=os.getenv("BUMBLE_LOG_LEVEL", "INFO"))
    asyncio.run(run_worker())


if __name__ == "__main__":
    main()
