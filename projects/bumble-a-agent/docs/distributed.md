# Distributed, vector and RPC extensions

## Rust / PyO3
The optional crate in `rust/` exports dense-vector cosine similarity and a runtime marker. Install from the repository root with `pip install maturin && maturin develop --manifest-path rust/Cargo.toml`. Python fallback is always available. This first native boundary is intentionally narrow; the orchestration scheduler remains Python.

## Redis Streams workers
Set `BUMBLE_REDIS_URL=redis://localhost:6379/0`. `RedisStreamQueue` exposes enqueue, consumer-group read and acknowledgement. Run multiple worker processes/hosts against the same Redis endpoint and stream/group. Production deployment still needs task handler registration, pending-entry reclaim, retry/dead-letter policy, idempotent effects, authentication, TLS, and observability. Acknowledgement is explicit and at-least-once delivery must be assumed. The Compose file starts API, Redis and one worker process; this is a local deployment baseline, not a hardened production cluster.

## Vector memory
`InMemoryVectorMemory` is for tests and small local sessions. `RedisVectorMemory` persists vectors as JSON in Redis hashes and performs exact cosine scans. This is not an ANN index and has O(N) query cost; use Redis Stack vector indexes or a dedicated vector database for large corpora. Embeddings are supplied by the caller: Bumble does not invent an embedding model.

## gRPC
Protocol contract: `proto/bumble/v1/agent.proto`. Install `pip install -e ".[grpc,grpc-codegen]"` and run `sh scripts/generate_proto.sh`; generated Python stubs are build artifacts and are not checked in. The async service adapter requires an orchestrator-compatible runtime exposing `run(task)` and `memory.get(trace_id)`. Start the optional service with `bumble-grpc` after generating stubs. Configure `BUMBLE_GRPC_HOST` and `BUMBLE_GRPC_PORT`. TLS, auth interceptors, quotas and deployment wiring are required before internet exposure.

## React Dev Console
Run API with `uvicorn bumble.api:app --reload`, then `cd web && npm install && npm run dev`. Vite proxies `/health` and `/v1/*` to port 8000. The console currently reads `/health`, `/v1/agents`, and submits `/v1/runs`; it shows session-local submissions, not a durable event stream or full run history. Set `VITE_BUMBLE_API` when serving separately.

## Benchmarks
Install the dev extras and run `PYTHONPATH=src python benchmarks/run.py --repeats 1000`. The harness emits raw samples and environment metadata. It measures cosine similarity, in-memory vector retrieval, and a local three-agent orchestration run. It is not a model-quality, distributed-scale, or competitor benchmark. Record hardware, OS, Python, dependency versions and commit SHA for comparable runs.
