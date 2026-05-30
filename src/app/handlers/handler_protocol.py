from typing import Protocol

from src.domain.task import Task


class TaskHandlerProtocol(Protocol):
    task_type: str
    async def handle_task(self, task: Task) -> None:
        ...
