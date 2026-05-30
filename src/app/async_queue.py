import asyncio
import itertools

from src.domain.task import Task
from src.infra.logger import main_logger


class AsyncTaskQueue:
    def __init__(self, maxsize: int = 0) -> None:
        self.queue: asyncio.PriorityQueue = asyncio.PriorityQueue(maxsize=maxsize)
        self.counter = itertools.count() # для Task с одинаковым приоритетом

    async def put(self, task: Task) -> None:
        await self.queue.put((-task.priority, next(self.counter), task)) # min-heap -> max-heap
        main_logger.debug(f"AsyncTaskQueue.put: task={task.id} priority={task.priority}")

    async def get(self) -> Task:
        _, _, task = await self.queue.get()
        main_logger.debug(f"AsyncTaskQueue.get: task={task.id}")
        return task

    def __len__(self) -> int:
        return self.queue.qsize()

    def empty(self) -> bool:
        return self.queue.empty()
