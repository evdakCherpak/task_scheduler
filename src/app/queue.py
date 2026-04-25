import heapq
import itertools
from collections.abc import Iterator
from typing import Self

from src.domain.task import Task, TaskStatus
from src.infra.logger import main_logger


class TaskQueue:
    def __init__(self) -> None:
        self.heap: list[tuple[int, int, Task]] = []
        self.counter = itertools.count()

    def put(self, task: Task) -> None:
        entry = (-task.priority, next(self.counter), task)
        heapq.heappush(self.heap, entry)
        main_logger.debug(f"TaskQueue.put: task={task.id} priority={task.priority}")

    def pop(self) -> Task:
        if not self.heap:
            raise IndexError("pop из пустой TaskQueue")
        _, _, task = heapq.heappop(self.heap)
        main_logger.debug(f"TaskQueue.pop: task={task.id}")
        return task

    def __len__(self) -> int:
        return len(self.heap)

    def __iter__(self) -> "TaskIterator":
        queue_copy_for_iter = [task for _, _, task in sorted(self.heap)]
        return TaskIterator(queue_copy_for_iter)

    def filter_by_status(self, status: TaskStatus) -> Iterator[Task]:
        return (task for task in self if task.status == status)

    def filter_by_priority_gte(self, priority: int) -> Iterator[Task]:
        return (task for task in self if task.priority >= priority)

    def filter_by_task_type(self, task_type: str) -> Iterator[Task]:
        return (task for task in self if task.task_type == task_type)

    def iter_pending(self) -> Iterator[Task]:
        return self.filter_by_status(TaskStatus.PENDING)

    @staticmethod
    def take(n: int, source: Iterator[Task]) -> Iterator[Task]:
        if n < 0:
            raise ValueError("take: n должно быть >= 0")
        for i, task in enumerate(source):
            if i >= n:
                return
            yield task


class TaskIterator:
    def __init__(self, queue_copy_for_iter: list[Task]) -> None:
        self.queue_copy_for_iter = queue_copy_for_iter
        self.index = 0

    def __iter__(self) -> Self:
        return self

    def __next__(self) -> Task:
        if self.index >= len(self.queue_copy_for_iter):
            raise StopIteration
        task = self.queue_copy_for_iter[self.index]
        self.index += 1
        return task
