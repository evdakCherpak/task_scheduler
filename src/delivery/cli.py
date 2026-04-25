from src.app.queue import TaskQueue
from src.infra.logger import main_logger


HIGH_PRIORITY_FOR_SHOW = 7


class CLI:
    def __init__(self, queue: TaskQueue) -> None:
        self.queue = queue

    def run(self) -> None:
        main_logger.debug("CLI: вывод очереди")
        self.print_all()
        self.print_high_priority()
        self.print_by_task_type("send_email")

    def print_all(self) -> None:
        print("\nЗадачи по приоритету")
        for task in self.queue:
            print(f"[{task.priority}] {task.task_type:<20} {task.payload}")

    def print_high_priority(self) -> None:
        print(f"\nЗадачи приоритет >={HIGH_PRIORITY_FOR_SHOW}")
        for task in self.queue.filter_by_priority_gte(HIGH_PRIORITY_FOR_SHOW):
            print(f"[{task.priority}] {task.task_type:<20} {task.description}")

    def print_by_task_type(self, task_type: str) -> None:
        print(f"\nЗадачи по типу {task_type}")
        first_three = TaskQueue.take(10, self.queue.filter_by_task_type(task_type))
        for task in first_three:
            print(f"[{task.priority}] {task.payload}")
