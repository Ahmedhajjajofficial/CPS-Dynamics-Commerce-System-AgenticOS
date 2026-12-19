import pytest

from bumble.native import cosine_similarity, runtime_version
from bumble.vector_memory import InMemoryVectorMemory


def test_cosine_similarity_and_validation():
    assert cosine_similarity([1.0, 0.0], [1.0, 0.0]) == pytest.approx(1.0)
    assert cosine_similarity([1.0, 0.0], [0.0, 1.0]) == pytest.approx(0.0)
    with pytest.raises(ValueError):
        cosine_similarity([1.0], [1.0, 2.0])


def test_native_runtime_reports_fallback_or_extension():
    assert runtime_version() in {"python-fallback", "bumble-native/0.1.0"}


@pytest.mark.asyncio
async def test_vector_memory_ranks_and_filters_dimensions():
    memory = InMemoryVectorMemory()
    await memory.put("a", "aligned", [1.0, 0.0], {"kind": "test"})
    await memory.put("b", "orthogonal", [0.0, 1.0])
    await memory.put("c", "different dimensions", [1.0])
    result = await memory.search([1.0, 0.0], limit=2)
    assert [item.key for item in result] == ["a", "b"]
    assert result[0].metadata == {"kind": "test"}
    with pytest.raises(ValueError):
        await memory.search([1.0, 0.0], limit=0)
