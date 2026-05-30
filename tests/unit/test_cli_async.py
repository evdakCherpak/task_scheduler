from src.delivery.cli_async import print_summary
from src.domain.task import Task, TaskStatus


def make_task(task_type="t", status=TaskStatus.DONE) -> Task:
    task = Task(task_type=task_type, description="d", priority=5)
    task.status = status
    return task


class TestPrintSummary:
    def test_total_count(self, capsys):
        print_summary([make_task(), make_task(), make_task()])
        assert "Обработано задач: 3" in capsys.readouterr().out

    def test_status_breakdown(self, capsys):
        tasks = [
            make_task(status=TaskStatus.DONE),
            make_task(status=TaskStatus.DONE),
            make_task(status=TaskStatus.FAILED),
        ]
        print_summary(tasks)
        out = capsys.readouterr().out
        assert "done: 2" in out
        assert "failed: 1" in out

    def test_type_breakdown(self, capsys):
        tasks = [make_task("a"), make_task("a"), make_task("b")]
        print_summary(tasks)
        out = capsys.readouterr().out
        assert "a: 2" in out
        assert "b: 1" in out

    def test_failed_section_present_only_with_failures(self, capsys):
        print_summary([make_task(status=TaskStatus.DONE)])
        assert "FAILED" not in capsys.readouterr().out

    def test_failed_section_lists_failed_tasks(self, capsys):
        failed = make_task(task_type="broken", status=TaskStatus.FAILED)
        print_summary([failed])
        out = capsys.readouterr().out
        assert "FAILED (1)" in out
        assert str(failed.id) in out

    def test_empty_list(self, capsys):
        print_summary([])
        assert "Обработано задач: 0" in capsys.readouterr().out
