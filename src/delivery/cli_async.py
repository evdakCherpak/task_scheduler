from collections import Counter

from src.domain.task import Task, TaskStatus


def print_summary(tasks: list[Task]) -> None:
    print(f"\nОбработано задач: {len(tasks)}")

    by_status = Counter(task.status.value for task in tasks)
    print("По статусам:")
    for status, count in by_status.items():
        print(f"  {status}: {count}")

    by_type = Counter(task.task_type for task in tasks)
    print("По типам:")
    for task_type, count in by_type.items():
        print(f"  {task_type}: {count}")

    failed = [t for t in tasks if t.status == TaskStatus.FAILED]
    if failed:
        print(f"\nFAILED ({len(failed)}):")
        for task in failed:
            print(f"  [{task.task_type}] {task.id} {task.payload}")
