import os
import uuid

import pytest

pytestmark = pytest.mark.skipif(not os.getenv("BUMBLE_TEST_REDIS_URL"), reason="Redis integration URL not configured")


@pytest.mark.asyncio
async def test_redis_vector_memory_round_trip():
    from bumble.vector_memory import RedisVectorMemory

    namespace = f"bumble:test:{uuid.uuid4().hex}"
    memory = RedisVectorMemory(os.environ["BUMBLE_TEST_REDIS_URL"], namespace=namespace)
    try:
        await memory.put("one", "first", [1.0, 0.0], {"source": "test"})
        result = await memory.search([1.0, 0.0])
        assert result[0].key == "one"
        assert result[0].score == pytest.approx(1.0)
    finally:
        await memory._redis.delete(f"{namespace}:one")
        await memory.close()


@pytest.mark.asyncio
async def test_redis_stream_enqueue_consume_ack():
    from bumble.distributed import RedisStreamQueue

    stream = f"bumble:test:{uuid.uuid4().hex}"
    queue = RedisStreamQueue(os.environ["BUMBLE_TEST_REDIS_URL"], stream=stream, group="test-workers")
    try:
        await queue.enqueue({"task_id": "t-1", "kind": "test"})
        messages = await queue.consume(consumer="pytest-a", block_ms=100)
        assert messages and messages[0][1]["task_id"] == "t-1"
        reclaimed = await queue.consume(consumer="pytest-b", block_ms=100, min_idle_ms=0)
        assert reclaimed and reclaimed[0][0] == messages[0][0]
        assert await queue.acknowledge(reclaimed[0][0]) == 1
    finally:
        await queue.redis.delete(stream)
        await queue.close()
