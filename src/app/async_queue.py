import asyncio
import itertools

from src.domain.task import Task


class AsyncTaskQueue:
    def __init__(self, maxsize: int = 0) -> None:
        self.queue: asyncio.PriorityQueue = asyncio.PriorityQueue(maxsize=maxsize)
        self.counter = itertools.count()

    async def put(self, task: Task) -> None:
        await self.queue.put((-task.priority, next(self.counter), task))

    async def get(self) -> Task:
        _, _, task = await self.queue.get()
        return task

    def __len__(self) -> int:
        return self.queue.qsize()

    def empty(self) -> bool:
        return self.queue.empty()

    def task_done(self) -> None:
        self.queue.task_done()

    async def join(self) -> None:
        await self.queue.join()
