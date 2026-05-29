from collections.abc import Iterator

from src.domain.exceptions import HandlerNotFoundError
from src.domain.handler_protocol import TaskHandlerProtocol
from src.infra.logger import main_logger


class HandlerRegistry:
    def __init__(self) -> None:
        self.handlers: dict[str, TaskHandlerProtocol] = {}

    def register(self, handler: TaskHandlerProtocol) -> None:
        if not isinstance(handler, TaskHandlerProtocol):
            raise TypeError(f"{type(handler).__name__} не реализует TaskHandlerProtocol")
        task_type = handler.task_type
        if task_type in self.handlers:
            main_logger.warning(f"Handler для {task_type!r} перезаписан")
        self.handlers[task_type] = handler

    def get(self, task_type: str) -> TaskHandlerProtocol:
        if task_type not in self.handlers:
            raise HandlerNotFoundError(f"Нет обработчика для типа {task_type!r}")
        return self.handlers[task_type]

    def __contains__(self, task_type: str) -> bool:
        return task_type in self.handlers

    def __iter__(self) -> Iterator[str]:
        return iter(self.handlers)

    def __len__(self) -> int:
        return len(self.handlers)
