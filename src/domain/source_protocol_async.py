from collections.abc import AsyncIterator
from typing import Protocol, runtime_checkable

from src.domain.task import Task


@runtime_checkable
class AsyncSourceProtocol(Protocol):
    def put_tasks(self) -> AsyncIterator[Task]: ...
