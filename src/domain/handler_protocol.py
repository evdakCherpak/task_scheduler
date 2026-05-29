from typing import Protocol, runtime_checkable

from src.domain.task import Task


@runtime_checkable
class TaskHandlerProtocol(Protocol):
    task_type: str
    async def handle_task(self, task: Task) -> None: ...
