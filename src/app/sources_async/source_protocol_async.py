from collections.abc import AsyncIterator
from typing import Protocol

from src.domain.task import Task


class AsyncSourceProtocol(Protocol):
    def put_tasks(self) -> AsyncIterator[Task]:
        ...
