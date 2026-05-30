import pytest

from src.app.sources_async.api import AsyncAPITaskSource
from src.app.sources_async.file import AsyncFileTaskSource
from src.app.sources_async.gen import AsyncGenTaskSource
from src.domain.exceptions import InvalidTaskTypeError
from src.domain.task import Task


class TestAsyncFileTaskSource:
    async def test_reads_all_tasks(self, json_file):
        source = AsyncFileTaskSource(filepath=json_file)
        tasks = [task async for task in source.put_tasks()]
        assert len(tasks) == 2

    async def test_payload_matches_file(self, json_file):
        source = AsyncFileTaskSource(filepath=json_file)
        tasks = [task async for task in source.put_tasks()]
        assert tasks[0].payload == {"path": "/tmp"}
        assert tasks[0].task_type == "cleanup"

    async def test_all_tasks_are_task_instances(self, json_file):
        source = AsyncFileTaskSource(filepath=json_file)
        tasks = [task async for task in source.put_tasks()]
        assert all(isinstance(t, Task) for t in tasks)

    async def test_nonexistent_file_raises(self):
        source = AsyncFileTaskSource(filepath="nonexistent.json")
        with pytest.raises(FileNotFoundError):
            _ = [task async for task in source.put_tasks()]


class TestAsyncGenTaskSource:
    async def test_finite_count(self):
        source = AsyncGenTaskSource(count=5, task_type="x", description="x", priority=5)
        tasks = [task async for task in source.put_tasks()]
        assert len(tasks) == 5

    async def test_all_tasks_are_task_instances(self):
        source = AsyncGenTaskSource(count=3, task_type="x", description="x", priority=5)
        tasks = [task async for task in source.put_tasks()]
        assert all(isinstance(t, Task) for t in tasks)

    async def test_unique_ids(self):
        source = AsyncGenTaskSource(count=10, task_type="x", description="x", priority=5)
        ids = [task.id async for task in source.put_tasks()]
        assert len(set(ids)) == 10

    async def test_payload_contains_number(self):
        source = AsyncGenTaskSource(count=3, task_type="x", description="x", priority=5)
        tasks = [task async for task in source.put_tasks()]
        assert [t.payload["number"] for t in tasks] == [0, 1, 2]

    async def test_infinite_yields_until_break(self):
        source = AsyncGenTaskSource(
            count=0, task_type="x", description="x", priority=5, infinite=True
        )
        tasks = []
        async for task in source.put_tasks():
            tasks.append(task)
            if len(tasks) >= 5:
                break
        assert len(tasks) == 5

    async def test_infinite_skips_count_validation(self):
        AsyncGenTaskSource(
            count=0, task_type="x", description="x", priority=5, infinite=True
        )

    async def test_invalid_count_raises(self):
        with pytest.raises(ValueError):
            AsyncGenTaskSource(count=-1, task_type="x", description="x", priority=5)

    async def test_invalid_task_type_raises_on_generate(self):
        source = AsyncGenTaskSource(count=1, task_type="   ", description="x", priority=5)
        with pytest.raises(InvalidTaskTypeError):
            _ = [t async for t in source.put_tasks()]

    async def test_interval_yields_correct_count(self):
        source = AsyncGenTaskSource(
            count=3, task_type="x", description="x", priority=5, interval=0.01
        )
        tasks = [task async for task in source.put_tasks()]
        assert len(tasks) == 3


class TestAsyncAPITaskSource:
    async def test_yields_three_tasks(self):
        source = AsyncAPITaskSource()
        tasks = [task async for task in source.put_tasks()]
        assert len(tasks) == 3

    async def test_all_tasks_are_task_instances(self):
        source = AsyncAPITaskSource()
        tasks = [task async for task in source.put_tasks()]
        assert all(isinstance(t, Task) for t in tasks)

    async def test_payloads_not_empty(self):
        source = AsyncAPITaskSource()
        tasks = [task async for task in source.put_tasks()]
        assert all(task.payload for task in tasks)

    async def test_repeat_call_returns_same_data(self):
        source = AsyncAPITaskSource()
        first = [task.task_type async for task in source.put_tasks()]
        second = [task.task_type async for task in source.put_tasks()]
        assert first == second
