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


@pytest.mark.asyncio
async def test_redis_worker_executes_and_persists_result(tmp_path):
    from bumble.distributed import RedisStreamQueue
    from bumble.models import RuntimeMetadata
    from bumble.runtime import Orchestrator
    from bumble.worker import process_message

    stream = f"bumble:test:{uuid.uuid4().hex}"
    queue = RedisStreamQueue(os.environ["BUMBLE_TEST_REDIS_URL"], stream=stream, group="worker-tests")
    task_id = uuid.uuid4().hex
    task = {
        "task_id": task_id,
        "kind": "run",
        "task": "exercise distributed worker",
        "metadata": RuntimeMetadata().model_dump(mode="json"),
    }
    try:
        await queue.enqueue(task)
        messages = await queue.consume(consumer="worker-test", block_ms=100)
        assert len(messages) == 1
        runtime = Orchestrator(db_path=str(tmp_path / "worker.sqlite"))
        result = await process_message(queue, runtime, messages[0][0], task)
        assert result["status"] == "completed"
        stored = await queue.redis.hgetall(f"bumble:task-status:{task_id}")
        assert stored["status"] == "completed"
        assert stored["trace_id"] == result["trace_id"]
        assert await queue.redis.xlen(f"{stream}:results") == 1
        pending = await queue.redis.xpending(stream, queue.group)
        assert pending["pending"] == 0
    finally:
        await queue.redis.delete(stream, f"{stream}:results", f"bumble:task-status:{task_id}")
        await queue.close()
