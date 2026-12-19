# Build status

## 0.2.0 extension increment

Added optional PyO3 native cosine primitive with Python fallback, Redis Streams consumer-group queue primitives, Redis hash-backed exact vector retrieval, protobuf/gRPC contract and optional async server adapter, React/Vite Dev Console, and a microbenchmark suite covering cosine, in-memory vector search, and local three-agent execution.

The extensions are intentionally not described as production-complete distributed orchestration. Redis task execution still needs a registered worker handler, pending-entry recovery, retries/dead-lettering, idempotency and security. Vector search is O(N) exact scan. gRPC requires generated stubs and deployment wiring. The console is REST-based and session-local.

CI workflow: `.github/workflows/bumble-extensions.yml`. Its latest run must pass before the increment is called validated. No multi-host scale or model-quality benchmark claims are made.
