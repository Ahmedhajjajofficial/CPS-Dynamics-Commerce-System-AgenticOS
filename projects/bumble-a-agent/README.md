# Bumble A Agent — Bumble B1.0

**Inspectable asynchronous multi-agent orchestration runtime.**

Status: **0.2.0 extension foundation**. The Python runtime, in-process DAG primitive, SQLite run history and REST API remain the baseline. This increment adds an optional Rust/PyO3 vector primitive, Redis Streams queue building blocks, Redis-backed vector persistence, a protobuf/gRPC contract and optional server adapter, a React/Vite operations console, and a reproducible microbenchmark entry point.

These extensions are deliberately modular. Redis queue primitives are not yet a complete autonomous distributed scheduler; the vector adapter uses exact scans rather than ANN; the gRPC server is not wired into the default API process; the console currently supports REST discovery and run submission; and the benchmark is not a model-quality comparison.

## Quick start

Requires Python 3.11+.

```bash
cd projects/bumble-a-agent
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
bumble agents
uvicorn bumble.api:app --reload
```

API docs: http://127.0.0.1:8000/docs

## Optional capabilities

- **Rust/PyO3:** `pip install maturin && maturin develop --manifest-path rust/Cargo.toml`. Python fallback is always available.
- **Redis:** `pip install -e ".[redis]"`; use `RedisStreamQueue` and `RedisVectorMemory` from `bumble.distributed` and `bumble.vector_memory`.
- **gRPC:** `pip install -e ".[grpc,grpc-codegen]"`, then `sh scripts/generate_proto.sh`. See `docs/distributed.md`.
- **React console:** `cd web && npm install && npm run dev`; API must run on port 8000.
- **Benchmarks:** `PYTHONPATH=src python benchmarks/run.py --repeats 1000`.

## Distributed architecture

```text
REST / React Console / gRPC
            |
      Python API nodes
            |
    Redis Streams queue  <----> worker processes on multiple hosts
            |
      shared task handlers

SQLite (local run history)     Redis hashes (vector memory starter)
```

The API exposes `POST /v1/dispatch` and `GET /v1/dispatch/{task_id}`. Run workers with `python -m bumble.worker`; the Compose stack starts one worker. Additional worker processes on separate hosts can share the same Redis URL. Redis Streams uses consumer groups, stale-pending reclamation and explicit acknowledgements; at-least-once delivery must be assumed. Production still needs retry limits/dead-letter handling, idempotent side effects, shared run-result persistence, security and metrics. SQLite remains local to each worker/API instance.

## Validation and limits

- Rust acceleration is optional and has a behaviorally compatible Python fallback.
- Redis vector search is O(N) exact cosine scan, not approximate nearest-neighbor search.
- The gRPC adapter requires generated protobuf stubs and an orchestrator-compatible runtime.
- The React console is a control-plane starter, not a full observability product or live event-stream UI.
- The benchmark harness measures a single vector primitive, not agent quality, swarm scale, or superiority over Gemini/Kimi/other models.

See `docs/architecture.md`, `docs/distributed.md`, and `docs/validation.md`.

## License

The included license is source-available and non-commercial; it is **not OSI-approved Open Source**. Obtain legal review before redistribution.
