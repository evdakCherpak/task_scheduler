import asyncio

from src.app.async_queue import AsyncTaskQueue
from src.app.handlers.email_handler import EmailHandler
from src.app.handlers.notification_handler import NotificationHandler
from src.app.handlers.registry import HandlerRegistry
from src.delivery.executor import Executor
from src.domain.task import Task, TaskStatus


def make_task(task_type="send_email", priority=5, payload=None) -> Task:
    return Task(task_type=task_type, description="d", priority=priority,
                payload=payload if payload is not None else {"to": "x@y.com"})


def make_registry() -> HandlerRegistry:
    registry = HandlerRegistry()
    registry.register(EmailHandler(delay=0.0))
    registry.register(NotificationHandler(delay=0.0))
    return registry


class TestExecutorLifecycle:
    async def test_aenter_starts_consumers(self):
        queue = AsyncTaskQueue()
        async with Executor(queue, make_registry(), workers=3) as executor:
            assert len(executor.consumers) == 3

    async def test_aexit_cancels_consumers(self):
        queue = AsyncTaskQueue()
        async with Executor(queue, make_registry(), workers=2) as executor:
            await asyncio.sleep(0.01)
        assert executor.consumers == []


class TestExecutorDispatch:
    async def test_known_type_handled_and_done(self):
        queue = AsyncTaskQueue()
        await queue.put(make_task())
        async with Executor(queue, make_registry(), workers=1) as executor:
            await executor.run()
        assert queue.empty()

    async def test_status_transitions_to_done(self):
        queue = AsyncTaskQueue()
        task = make_task()
        await queue.put(task)
        async with Executor(queue, make_registry(), workers=1) as executor:
            await executor.run()
        assert task.status == TaskStatus.DONE

    async def test_unknown_type_marks_failed(self):
        queue = AsyncTaskQueue()
        task = make_task(task_type="unknown_type")
        await queue.put(task)
        async with Executor(queue, make_registry(), workers=1) as executor:
            await executor.run()
        assert task.status == TaskStatus.FAILED

    async def test_handler_exception_marks_failed(self):
        class BrokenHandler:
            task_type = "broken"
            async def handle_task(self, task):
                raise RuntimeError("дохлый handler")

        registry = HandlerRegistry()
        registry.register(BrokenHandler())
        queue = AsyncTaskQueue()
        task = make_task(task_type="broken")
        await queue.put(task)
        async with Executor(queue, registry, workers=1) as executor:
            await executor.run()
        assert task.status == TaskStatus.FAILED

    async def test_failed_handler_does_not_stop_executor(self):
        class BrokenHandler:
            task_type = "broken"
            async def handle_task(self, task):
                raise RuntimeError("дохлый handler")

        registry = HandlerRegistry()
        registry.register(BrokenHandler())
        registry.register(EmailHandler(delay=0.0))

        queue = AsyncTaskQueue()
        await queue.put(make_task(task_type="broken"))
        ok_task = make_task()
        await queue.put(ok_task)

        async with Executor(queue, registry, workers=1) as executor:
            await executor.run()
        assert ok_task.status == TaskStatus.DONE


class TestExecutorConcurrency:
    async def test_concurrent_workers_process_multiple_tasks(self):
        queue = AsyncTaskQueue()
        tasks = [make_task() for _ in range(10)]
        for t in tasks:
            await queue.put(t)
        async with Executor(queue, make_registry(), workers=4) as executor:
            await executor.run()
        assert all(t.status == TaskStatus.DONE for t in tasks)

    async def test_concurrency_limit_through_consumer_count(self):
        """Параллелизм ограничен числом consumer-корутин."""
        currently_running = 0
        max_seen = 0

        class TrackingHandler:
            task_type = "track"
            async def handle_task(self, task):
                nonlocal currently_running, max_seen
                currently_running += 1
                max_seen = max(max_seen, currently_running)
                await asyncio.sleep(0.02)
                currently_running -= 1

        registry = HandlerRegistry()
        registry.register(TrackingHandler())

        queue = AsyncTaskQueue()
        for _ in range(10):
            await queue.put(make_task(task_type="track"))

        async with Executor(queue, registry, workers=3) as executor:
            await executor.run()

        assert max_seen <= 3
