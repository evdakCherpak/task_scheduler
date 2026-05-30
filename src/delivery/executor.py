import asyncio

from src.app.async_queue import AsyncTaskQueue
from src.app.handlers.registry import HandlerRegistry
from src.domain.exceptions import HandlerNotFoundError
from src.domain.task import Task, TaskStatus
from src.infra.logger import main_logger


class Executor:
    """workers => consumer-корутины разбирают очередь"""

    def __init__(
        self,
        queue: AsyncTaskQueue,
        registry: HandlerRegistry,
        workers: int = 4,
    ) -> None:
        self.queue = queue
        self.registry = registry
        self.workers = workers
        self.consumers: list[asyncio.Task] = []
        self.to_print: list[Task] = []

    async def __aenter__(self) -> "Executor":
        self.consumers = [asyncio.create_task(self.consume()) for _ in range(self.workers)]
        main_logger.info(f"Executor: запущено {self.workers} воркеров")
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        for consumer in self.consumers:
            consumer.cancel()
        await asyncio.gather(*self.consumers, return_exceptions=True)
        self.consumers = []
        main_logger.info("Executor: воркеры остановлены")

    async def run(self) -> None:
        await self.queue.join()
        main_logger.info("Executor: очередь обработана")

    async def consume(self) -> None:
        while True:
            task = await self.queue.get()
            try:
                await self.dispatch(task)
            finally:
                self.queue.task_done()

    async def dispatch(self, task: Task) -> None:
        try:
            handler = self.registry.get(task.task_type)
        except HandlerNotFoundError:
            task.status = TaskStatus.FAILED
            main_logger.error(f"Нет handler-а для {task.task_type!r}, task {task.id} -> FAILED")
            self.to_print.append(task)
            return

        task.status = TaskStatus.RUNNING
        try:
            await handler.handle_task(task)
            task.status = TaskStatus.DONE
        except asyncio.CancelledError:
            raise
        except Exception:
            task.status = TaskStatus.FAILED
            main_logger.exception(f"Handler упал на task {task.id}")
        self.to_print.append(task)
