import pytest
from src.app.queue import TaskIterator, TaskQueue
from src.domain.task import Task, TaskStatus


class TestQueueBasics:
    def test_empty_len(self, empty_queue):
        assert len(empty_queue) == 0
        assert not empty_queue

    def test_put_grows(self, empty_queue):
        empty_queue.put(Task(task_type="t", description="d", priority=5))
        assert len(empty_queue) == 1
        assert empty_queue

    def test_pop_decreases(self, queue_with_tasks):
        before = len(queue_with_tasks)
        task = queue_with_tasks.pop()
        assert isinstance(task, Task)
        assert len(queue_with_tasks) == before - 1

    def test_pop_empty_raises(self, empty_queue):
        with pytest.raises(IndexError, match="пустой"):
            empty_queue.pop()


class TestQueuePriority:
    def test_pop_highest_first(self, queue_with_tasks):
        priorities = [queue_with_tasks.pop().priority for _ in range(len(queue_with_tasks))]
        assert priorities == sorted(priorities, reverse=True)

    def test_iter_in_priority_order(self, queue_with_tasks):
        priorities = [task.priority for task in queue_with_tasks]
        assert priorities == sorted(priorities, reverse=True)

    def test_fifo_within_priority(self, empty_queue, tasks_same_priority):
        for task in tasks_same_priority:
            empty_queue.put(task)
        order = [empty_queue.pop().task_type for _ in range(3)]
        assert order == ["first", "second", "third"]


class TestQueueIteration:
    def test_iter_preserves_queue(self, queue_with_tasks):
        before = len(queue_with_tasks)
        list(queue_with_tasks)
        assert len(queue_with_tasks) == before

    def test_repeatable_iter(self, queue_with_tasks):
        first = [task.id for task in queue_with_tasks]
        second = [task.id for task in queue_with_tasks]
        assert first == second

    def test_new_iterator_each_call(self, queue_with_tasks):
        it1 = iter(queue_with_tasks)
        it2 = iter(queue_with_tasks)
        assert it1 is not it2


class TestQueueBuiltins:
    def test_for_loop(self, queue_with_tasks):
        assert sum(1 for _ in queue_with_tasks) == 3

    def test_list(self, queue_with_tasks):
        materialized = list(queue_with_tasks)
        assert len(materialized) == 3
        assert all(isinstance(t, Task) for t in materialized)

    def test_len(self, queue_with_tasks):
        assert len(queue_with_tasks) == 3


class TestQueueFilters:
    def test_by_status(self, queue_with_tasks):
        first = next(iter(queue_with_tasks))
        first.status = TaskStatus.DONE
        done = list(queue_with_tasks.filter_by_status(TaskStatus.DONE))
        assert [t.id for t in done] == [first.id]

    def test_by_priority_gte(self, queue_with_tasks):
        high = list(queue_with_tasks.filter_by_priority_gte(5))
        assert all(t.priority >= 5 for t in high)
        assert len(high) == 2

    def test_by_priority_empty(self, queue_with_tasks):
        assert list(queue_with_tasks.filter_by_priority_gte(11)) == []

    def test_by_task_type(self, queue_with_tasks):
        emails = list(queue_with_tasks.filter_by_task_type("send_email"))
        assert all(t.task_type == "send_email" for t in emails)
        assert len(emails) == 1

    def test_pending(self, queue_with_tasks):
        pending = list(queue_with_tasks.iter_pending())
        assert len(pending) == 3
        assert all(t.status == TaskStatus.PENDING for t in pending)

    def test_filter_is_generator(self, queue_with_tasks):
        result = queue_with_tasks.filter_by_priority_gte(1)
        assert hasattr(result, "__next__")


class TestQueueTake:
    def test_take_n(self, queue_with_tasks):
        assert len(list(TaskQueue.take(2, iter(queue_with_tasks)))) == 2

    def test_take_zero(self, queue_with_tasks):
        assert list(TaskQueue.take(0, iter(queue_with_tasks))) == []

    def test_take_more_than_available(self, queue_with_tasks):
        assert len(list(TaskQueue.take(100, iter(queue_with_tasks)))) == 3

    def test_take_negative_raises(self, queue_with_tasks):
        with pytest.raises(ValueError):
            list(TaskQueue.take(-1, iter(queue_with_tasks)))

    def test_take_chains_with_filter(self, queue_with_tasks):
        result = list(TaskQueue.take(1, queue_with_tasks.filter_by_priority_gte(1)))
        assert len(result) == 1


class TestTaskIterator:
    def test_iter_returns_self(self):
        it = TaskIterator([])
        assert iter(it) is it

    def test_walks_in_order(self, tasks):
        it = TaskIterator(tasks)
        assert [next(it) for _ in range(3)] == tasks

    def test_exhausted_raises(self, tasks):
        it = TaskIterator(tasks)
        for _ in range(3):
            next(it)
        with pytest.raises(StopIteration):
            next(it)
