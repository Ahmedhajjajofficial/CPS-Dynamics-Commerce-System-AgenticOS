"""Reproducible microbenchmarks; reports raw samples, never claims model superiority."""
from __future__ import annotations

import argparse
import json
import platform
import statistics
import time

from bumble.native import cosine_similarity, runtime_version


def measure(fn, repeats: int) -> dict[str, float | list[float]]:
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - start) * 1000)
    return {"median_ms": statistics.median(samples), "min_ms": min(samples), "samples_ms": samples}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repeats", type=int, default=1000)
    args = parser.parse_args()
    if args.repeats < 1:
        parser.error("--repeats must be positive")
    left = [float(i % 17) for i in range(768)]
    right = [float((i + 3) % 19) for i in range(768)]
    report = {
        "environment": {"python": platform.python_version(), "platform": platform.platform(), "native_runtime": runtime_version()},
        "benchmarks": {"cosine_similarity_768d": measure(lambda: cosine_similarity(left, right), args.repeats)},
        "notes": "Microbenchmark only. Compare identical hardware, dependencies, inputs and repeat counts.",
    }
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
