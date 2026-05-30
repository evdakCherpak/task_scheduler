import asyncio

import pytest

from src.app.async_queue import AsyncTaskQueue
from src.domain.task import Task


class TestAsyncQueueBasics:
    async def test_empty_len(self):
        queue = AsyncTaskQueue()
        assert len(queue) == 0
        assert queue.empty()

    async def test_put_then_get(self):
        queue = AsyncTaskQueue()
        task = Task(task_type="t", description="d", priority=5)
        await queue.put(task)
        assert len(queue) == 1
        retrieved = await queue.get()
        assert retrieved is task

    async def test_len_after_puts(self, tasks):
        queue = AsyncTaskQueue()
        for task in tasks:
            await queue.put(task)
        assert len(queue) == 3


class TestAsyncQueuePriority:
    async def test_highest_priority_first(self, tasks):
        queue = AsyncTaskQueue()
        for task in tasks:
            await queue.put(task)
        priorities = [(await queue.get()).priority for _ in range(3)]
        assert priorities == sorted(priorities, reverse=True)

    async def test_fifo_within_priority(self, tasks_same_priority):
        queue = AsyncTaskQueue()
        for task in tasks_same_priority:
            await queue.put(task)
        order = [(await queue.get()).task_type for _ in range(3)]
        assert order == ["first", "second", "third"]


class TestAsyncQueueBlocking:
    async def test_get_blocks_when_empty(self):
        queue = AsyncTaskQueue()
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(queue.get(), timeout=0.05)

    async def test_put_blocks_when_full(self):
        queue = AsyncTaskQueue(maxsize=2)
        await queue.put(Task(task_type="a", description="d", priority=5))
        await queue.put(Task(task_type="b", description="d", priority=5))
        with pytest.raises(asyncio.TimeoutError):
            await asyncio.wait_for(
                queue.put(Task(task_type="c", description="d", priority=5)),
                timeout=0.05,
            )

    async def test_put_unblocks_after_get(self):
        queue = AsyncTaskQueue(maxsize=1)
        await queue.put(Task(task_type="a", description="d", priority=5))
        async def consume():
            await asyncio.sleep(0.01)
            await queue.get()
        consumer = asyncio.create_task(consume())
        await asyncio.wait_for(
            queue.put(Task(task_type="b", description="d", priority=5)),
            timeout=0.1,
        )
        await consumer
        assert len(queue) == 1
