import asyncio
from collections.abc import AsyncIterator
from typing import Any

from src.domain.task import Task


class AsyncGenTaskSource:
    def __init__(
        self,
        count: int,
        task_type: str,
        description: str,
        priority: int,
        payload: dict[str, Any] | None = None,
        infinite: bool = False,
    ) -> None:
        if not infinite and count < 1:
            raise ValueError("Число генерируемых задач должно быть >= 1")
        self.count = count
        self.task_type = task_type
        self.description = description
        self.priority = priority
        self.payload = payload or {}
        self.infinite = infinite

    async def put_tasks(self) -> AsyncIterator[Task]:
        i = 0
        while self.infinite or i < self.count:
            yield Task(
                task_type=self.task_type,
                description=self.description,
                priority=self.priority,
                payload={**self.payload, "number": i},
            )
            await asyncio.sleep(0)
            i += 1
