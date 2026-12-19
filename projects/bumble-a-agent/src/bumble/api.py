"""FastAPI service."""
import os
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Query

from .distributed import RedisStreamQueue
from .models import RunRequest
from .runtime import Orchestrator

app = FastAPI(title="Bumble A Agent", version="0.2.0",
              description="Inspectable asynchronous multi-agent orchestration runtime.")
runtime = Orchestrator()


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "bumble-a-agent"}


@app.get("/v1/agents")
async def agents() -> list[dict[str, object]]:
    return runtime.registry.describe()


@app.post("/v1/runs")
async def create_run(request: RunRequest) -> dict[str, object]:
    try:
        record = await runtime.run(request.task, request.metadata)
        return record.model_dump(mode="json")
    except KeyError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc


@app.get("/v1/runs/{trace_id}")
async def get_run(trace_id: str) -> dict[str, object]:
    record = runtime.memory.get(trace_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return record.model_dump(mode="json")


@app.get("/v1/memory/recent")
async def recent_runs(limit: int = Query(default=20, ge=1, le=100)) -> list[dict[str, object]]:
    return runtime.memory.recent(limit)


@app.post("/v1/dispatch")
async def dispatch_run(request: RunRequest) -> dict[str, str]:
    """Queue a run for execution by any connected Redis worker."""
    redis_url = os.getenv("BUMBLE_REDIS_URL")
    if not redis_url:
        raise HTTPException(status_code=503, detail="Distributed dispatch requires BUMBLE_REDIS_URL")
    queue = RedisStreamQueue(redis_url)
    task_id = str(uuid4())
    try:
        message_id = await queue.enqueue({
            "task_id": task_id,
            "kind": "run",
            "task": request.task,
            "metadata": request.metadata.model_dump(mode="json"),
        })
        return {"task_id": task_id, "message_id": message_id, "status": "queued"}
    finally:
        await queue.close()


@app.get("/v1/dispatch/{task_id}")
async def get_dispatch_status(task_id: str) -> dict[str, str]:
    """Read the shared Redis status record for a distributed task."""
    redis_url = os.getenv("BUMBLE_REDIS_URL")
    if not redis_url:
        raise HTTPException(status_code=503, detail="Distributed status requires BUMBLE_REDIS_URL")
    queue = RedisStreamQueue(redis_url)
    try:
        result = await queue.redis.hgetall(f"bumble:task-status:{task_id}")
        if not result:
            raise HTTPException(status_code=404, detail="Distributed task not found or expired")
        return result
    finally:
        await queue.close()
