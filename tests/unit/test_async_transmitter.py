import asyncio
from collections.abc import AsyncIterator


from src.app.async_queue import AsyncTaskQueue
from src.app.async_transmitter import AsyncTransmitter
from src.app.sources_async.api import AsyncAPITaskSource
from src.app.sources_async.gen import AsyncGenTaskSource
from src.domain.task import Task


class BrokenSource:
    async def put_tasks(self) -> AsyncIterator[Task]:
        yield Task(task_type="ok", description="d", priority=5)
        raise RuntimeError("source умер")


class TestAsyncTransmitterLifecycle:
    async def test_aenter_starts_drains(self):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(AsyncAPITaskSource())
        async with transmitter:
            assert len(transmitter.drains) == 1

    async def test_aexit_cancels_drains(self):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(
            AsyncGenTaskSource(count=0, task_type="x", description="d", priority=5, infinite=True)
        )
        async with transmitter:
            await asyncio.sleep(0.01)
        assert transmitter.drains == []

    async def test_empty_transmitter_works(self):
        queue = AsyncTaskQueue()
        async with AsyncTransmitter(queue):
            pass
        assert len(queue) == 0


class TestAsyncTransmitterDrain:
    async def test_finite_source_fills_queue(self):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(AsyncAPITaskSource())
        async with transmitter:
            await transmitter.wait()
        assert len(queue) == 3

    async def test_multiple_finite_sources(self):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(AsyncAPITaskSource())
        transmitter.add_source(
            AsyncGenTaskSource(count=5, task_type="x", description="d", priority=5)
        )
        async with transmitter:
            await transmitter.wait()
        assert len(queue) == 8

    async def test_infinite_source_keeps_yielding(self):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(
            AsyncGenTaskSource(count=0, task_type="x", description="d", priority=5, infinite=True)
        )
        async with transmitter:
            await asyncio.sleep(0.02)
            count = len(queue)
        assert count > 0

    async def test_broken_source_logged_others_continue(self, caplog):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(BrokenSource())
        transmitter.add_source(AsyncAPITaskSource())
        async with transmitter:
            await transmitter.wait()
        assert "BrokenSource" in caplog.text
        assert len(queue) == 4  # 1 from broken + 3 from api

    async def test_sources_drain_concurrently(self):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        # два источника по 5 задач — порядок должен чередоваться, не подряд
        transmitter.add_source(
            AsyncGenTaskSource(count=5, task_type="a", description="d", priority=5)
        )
        transmitter.add_source(
            AsyncGenTaskSource(count=5, task_type="b", description="d", priority=5)
        )
        async with transmitter:
            await transmitter.wait()
        types_in_put_order = []
        while not queue.empty():
            types_in_put_order.append((await queue.get()).task_type)
        # если бы дренили последовательно, было бы 5 раз 'a' подряд потом 5 'b'
        # при concurrent drain первые задачи должны идти вперемешку
        first_two = types_in_put_order[:2]
        assert first_two[0] != first_two[1] or len(set(types_in_put_order[:4])) > 1


class TestAsyncTransmitterAddSource:
    async def test_add_source_appends(self):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(AsyncAPITaskSource())
        transmitter.add_source(AsyncAPITaskSource())
        assert len(transmitter.sources) == 2

    async def test_add_source_logs(self, caplog):
        queue = AsyncTaskQueue()
        transmitter = AsyncTransmitter(queue)
        transmitter.add_source(AsyncAPITaskSource())
        assert "AsyncAPITaskSource" in caplog.text
