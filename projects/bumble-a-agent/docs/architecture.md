# Bumble B1.0 — Runtime Architecture

## Current execution path

1. The REST API or CLI validates a task and RuntimeMetadata.
2. AgentRegistry resolves the requested agent identities.
3. Orchestrator dispatches selected agents concurrently (bounded to 16).
4. Each agent has an independent timeout and failure boundary.
5. The runtime stores the full RunRecord in SQLite and publishes lifecycle events to in-process subscribers.

## ExecutionGraph

The bumble.graph.ExecutionGraph module provides a separate dependency-aware DAG primitive:
- validates unknown dependencies and cycles before execution;
- runs independent ready nodes concurrently under a configured limit;
- passes dependency outputs to downstream nodes;
- marks descendants blocked after a dependency fails while allowing independent branches to finish.

It is an in-process primitive. Durable queues, retries, crash recovery, distributed workers, and persisted graph state are not implemented in this release.

## Trust boundaries

- Metadata is strict configuration, not model capability control.
- Built-in agents are deterministic examples, not autonomous model agents.
- No external tool execution or shell execution is enabled by default.
- SQLite is intended for local development and single-process use.
- Do not expose the API publicly without authentication, rate limits, network policy, and a production database review.
