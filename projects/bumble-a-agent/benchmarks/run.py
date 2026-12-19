"""Reproducible microbenchmark suite for runtime primitives and local orchestration."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import platform
import statistics
import time

from bumble.native import cosine_similarity, runtime_version
from bumble.runtime import Orchestrator
from bumble.vector_memory import InMemoryVectorMemory


def measure_sync(fn, repeats: int) -> dict[str, float | list[float]]:
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - start) * 1000)
    return {"median_ms": statistics.median(samples), "min_ms": min(samples), "samples_ms": samples}


async def measure_async(fn, repeats: int) -> dict[str, float | list[float]]:
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        await fn()
        samples.append((time.perf_counter() - start) * 1000)
    return {"median_ms": statistics.median(samples), "min_ms": min(samples), "samples_ms": samples}


async def run_suite(repeats: int) -> dict[str, object]:
    left = [float(i % 17) for i in range(768)]
    right = [float((i + 3) % 19) for i in range(768)]
    vector_memory = InMemoryVectorMemory()
    query = [float(i % 11) for i in range(128)]
    for index in range(100):
        await vector_memory.put(f"doc-{index}", f"document {index}", [float((i + index) % 11) for i in range(128)])
    orchestrator = Orchestrator(db_path=":memory:")
    # SQLite :memory: databases are connection-local, so use a single persistent connection
    # through a temporary on-disk database for realistic per-run persistence timing.
    import tempfile
    from pathlib import Path
    with tempfile.TemporaryDirectory() as directory:
        orchestrator = Orchestrator(db_path=str(Path(directory) / "runs.sqlite"))
        cases = {
            "cosine_similarity_768d": measure_sync(lambda: cosine_similarity(left, right), repeats),
            "vector_search_100x128d": await measure_async(lambda: vector_memory.search(query, limit=5), repeats),
            "orchestrator_run_3_agents": await measure_async(lambda: orchestrator.run("benchmark task"), repeats),
        }
    return {
        "environment": {
            "python": platform.python_version(),
            "platform": platform.platform(),
            "native_runtime": runtime_version(),
            "commit": os.getenv("GITHUB_SHA", "not-recorded"),
        },
        "configuration": {"repeats": repeats, "vector_corpus_size": 100, "vector_dimensions": 128},
        "benchmarks": cases,
        "notes": "Microbenchmarks only. No model-quality or competitor superiority claim. Compare identical hardware, dependencies, inputs and commits.",
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=20)
    args = parser.parse_args()
    if args.repeats < 1 or args.repeats > 10000:
        parser.error("--repeats must be between 1 and 10000")
    print(json.dumps(asyncio.run(run_suite(args.repeats)), indent=2))


if __name__ == "__main__":
    main()
