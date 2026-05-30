from collections.abc import Iterator, Sequence

from src.app.queue import TaskQueue
from src.app.sources.source_protocol import TaskSourceProtocol
from src.domain.task import Task
from src.infra.logger import main_logger


class Transmitter:
    def __init__(self, sources: Sequence[TaskSourceProtocol] | None = None) -> None:
        self.sources: list[TaskSourceProtocol] = list(sources) if sources else []

    def add_source(self, source: TaskSourceProtocol) -> None:
        self.sources.append(source)

    def iter_tasks(self) -> Iterator[Task]:
        main_logger.debug(f"Transmitter: берет задачи из {len(self.sources)} источников")
        iters = [iter(src.put_tasks()) for src in self.sources]
        while iters:
            alive = []
            for task_gen in iters:
                try:
                    yield next(task_gen)
                    alive.append(task_gen)
                except StopIteration:
                    pass
            iters = alive

    def push(self, queue: TaskQueue, max_tasks: int | None = None) -> int:
        count = 0
        for task in self.iter_tasks():
            if max_tasks is not None and count >= max_tasks:
                main_logger.debug(f"Transmitter.push: достигнут лимит {max_tasks}")
                break
            queue.put(task)
            count += 1
        main_logger.info(f"Transmitter.push: в очередь поставлено {count} задач")
        return count
