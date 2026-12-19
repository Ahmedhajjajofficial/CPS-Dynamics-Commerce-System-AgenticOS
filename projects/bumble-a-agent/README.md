# Bumble A Agent — Bumble B1.0

**Inspectable asynchronous multi-agent orchestration runtime.**

Status: **0.1.0 functional foundation**. This release includes concurrent in-process agent execution, a dependency-aware DAG primitive, typed metadata, agent registry, SQLite run history, REST API, CLI, Docker, and tests. It does not claim frontier-model parity or production-grade distributed execution.

## Quick start

Requires Python 3.11+.

```bash
cd projects/bumble-a-agent
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
bumble agents
bumble run "Design an inventory workflow"
uvicorn bumble.api:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Implemented
- Async concurrent dispatch to registered agents with per-agent timeout and failure isolation.
- Dependency-aware DAG primitive with cycle detection, concurrency limits, and failed-dependency blocking.
- Typed, strict metadata schema and agent identity registry.
- SQLite persistence for run records and bounded recent history.
- FastAPI health, agent discovery, run creation, run lookup, and memory endpoints.
- CLI, Docker Compose, CI workflow, and automated tests.

## Architecture
```text
CLI / REST API -> Orchestrator -> Agent Registry -> Async Agent Workers
                         |                 |
                         +---- Event Bus --+
                         |
                     SQLite Memory

ExecutionGraph: DAG validation -> concurrent ready nodes -> dependency results
```

The scheduler and event bus are in-process. Built-in agents are deterministic demonstration workers, not LLMs. External model/tool adapters, Redis, vector retrieval, gRPC, Rust acceleration, distributed scheduling, and a React Dev Console remain roadmap items.

See docs/architecture.md for execution and trust boundaries.

## Metadata
```json
{"schema_version":"1.0.0","reasoning_mode":"balanced","active_experts":["planner","analyst","validator"],"compute_policy":"bounded","context":{"project":"Bumble B1.0"},"retention_days":30}
```
Metadata configures this runtime; it cannot change the underlying model's capabilities. Do not store secrets or sensitive personal data in it.

## Configuration
- `BUMBLE_DB_PATH`: SQLite database path (default `./.bumble/bumble.db`)

## Docker
`docker compose up --build`

## Development
```bash
pip install -e ".[dev]"
ruff check src tests
pytest -q
```

## Roadmap
Durable DAG state/retries, Redis workers, Rust/PyO3 measured hot paths, vector retrieval, gRPC, SDK, live Dev Console, tool sandbox/policy controls, and reproducible quality benchmarks.

No benchmark superiority is claimed. Comparisons require fixed datasets, model versions, prompts, hardware, and repeated runs.

## License
The included license is source-available and non-commercial; it is **not OSI-approved Open Source**. Obtain legal review before redistribution.
