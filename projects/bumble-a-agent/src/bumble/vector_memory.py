"""Vector memory adapters. Redis mode is a portable exact-scan starter, not ANN search."""
from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import Any, Protocol

from bumble.native import cosine_similarity


@dataclass(frozen=True)
class MemoryMatch:
    key: str
    score: float
    text: str
    metadata: dict[str, Any]


class VectorMemory(Protocol):
    async def put(self, key: str, text: str, vector: list[float], metadata: dict[str, Any] | None = None) -> None: ...
    async def search(self, vector: list[float], limit: int = 5) -> list[MemoryMatch]: ...


class InMemoryVectorMemory:
    def __init__(self) -> None:
        self._items: dict[str, tuple[str, list[float], dict[str, Any]]] = {}

    async def put(self, key: str, text: str, vector: list[float], metadata: dict[str, Any] | None = None) -> None:
        if not vector or not all(math.isfinite(x) for x in vector):
            raise ValueError("vector must be non-empty and finite")
        self._items[key] = (text, list(vector), metadata or {})

    async def search(self, vector: list[float], limit: int = 5) -> list[MemoryMatch]:
        if limit < 1:
            raise ValueError("limit must be positive")
        matches = []
        for key, (text, candidate, metadata) in self._items.items():
            if len(candidate) == len(vector):
                matches.append(MemoryMatch(key, cosine_similarity(vector, candidate), text, metadata))
        return sorted(matches, key=lambda item: item.score, reverse=True)[:limit]


class RedisVectorMemory:
    """Redis-backed storage with exact cosine scan; use Redis Stack ANN for large corpora."""
    def __init__(self, url: str, namespace: str = "bumble:memory") -> None:
        try:
            from redis.asyncio import Redis
        except ImportError as exc:
            raise RuntimeError("Install the 'redis' optional dependency") from exc
        self._redis = Redis.from_url(url, decode_responses=True)
        self._namespace = namespace.rstrip(":")

    async def put(self, key: str, text: str, vector: list[float], metadata: dict[str, Any] | None = None) -> None:
        if not vector or not all(math.isfinite(x) for x in vector):
            raise ValueError("vector must be non-empty and finite")
        await self._redis.hset(f"{self._namespace}:{key}", mapping={
            "text": text, "vector": json.dumps(vector), "metadata": json.dumps(metadata or {}),
        })

    async def search(self, vector: list[float], limit: int = 5) -> list[MemoryMatch]:
        if limit < 1:
            raise ValueError("limit must be positive")
        matches: list[MemoryMatch] = []
        async for key in self._redis.scan_iter(match=f"{self._namespace}:*", count=200):
            item = await self._redis.hgetall(key)
            candidate = json.loads(item.get("vector", "[]"))
            if len(candidate) == len(vector):
                matches.append(MemoryMatch(
                    key.removeprefix(f"{self._namespace}:"),
                    cosine_similarity(vector, candidate),
                    item.get("text", ""),
                    json.loads(item.get("metadata", "{}")),
                ))
        return sorted(matches, key=lambda item: item.score, reverse=True)[:limit]

    async def close(self) -> None:
        await self._redis.aclose()
