"""Optional Rust acceleration with a behaviorally compatible Python fallback."""
from __future__ import annotations

try:
    from bumble_native import cosine_similarity as _native_cosine
    from bumble_native import runtime_version
except ImportError:  # Rust extension is deliberately optional.
    _native_cosine = None

    def runtime_version() -> str:
        return "python-fallback"


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("vectors must have equal dimensions")
    if not left:
        raise ValueError("vectors must not be empty")
    if _native_cosine is not None:
        return float(_native_cosine(left, right))
    dot = sum(a * b for a, b in zip(left, right, strict=True))
    l2 = sum(a * a for a in left) ** 0.5
    r2 = sum(b * b for b in right) ** 0.5
    return dot / (l2 * r2) if l2 and r2 else 0.0
