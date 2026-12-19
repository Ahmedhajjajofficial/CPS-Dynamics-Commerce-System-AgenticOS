"""FastAPI service."""
from fastapi import FastAPI, HTTPException, Query
from .models import RunRequest
from .runtime import Orchestrator

app = FastAPI(title="Bumble A Agent", version="0.1.0",
              description="Inspectable in-process multi-agent orchestration runtime.")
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
