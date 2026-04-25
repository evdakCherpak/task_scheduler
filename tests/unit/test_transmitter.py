import pytest
from src.app.transmitter import Transmitter
from src.domain.task import Task


class WithoutPutTasks:
    ...


class TestTransmitter:
    def test_add_and_iter(self, api_source):
        transmitter = Transmitter()
        transmitter.add_source(api_source)
        tasks = list(transmitter.iter_tasks())
        assert len(tasks) == 3
        assert all(isinstance(t, Task) for t in tasks)

    def test_iter_total_count_across_sources(self, api_source, gen_source):
        transmitter = Transmitter(sources=[api_source, gen_source])
        assert len(list(transmitter.iter_tasks())) == 13

    def test_iter_interleaves_sources(self, api_source, gen_source):
        transmitter = Transmitter(sources=[api_source, gen_source])
        first_two_types = [task.task_type for task in transmitter.iter_tasks()][:2]
        assert first_two_types[0] != first_two_types[1]

    def test_invalid_source_raises(self):
        transmitter = Transmitter()
        transmitter.add_source(WithoutPutTasks())
        with pytest.raises(AttributeError):
            list(transmitter.iter_tasks())

    def test_init_empty(self):
        assert list(Transmitter().iter_tasks()) == []

    def test_init_with_sources(self, api_source):
        assert len(list(Transmitter(sources=[api_source]).iter_tasks())) == 3


class TestTransmitterPush:
    def test_returns_count(self, api_source, empty_queue):
        assert Transmitter(sources=[api_source]).push(empty_queue) == 3

    def test_fills_queue(self, api_source, empty_queue):
        Transmitter(sources=[api_source]).push(empty_queue)
        assert len(empty_queue) == 3

    def test_max_tasks_limits(self, gen_source, empty_queue):
        pushed = Transmitter(sources=[gen_source]).push(empty_queue, max_tasks=4)
        assert pushed == 4
        assert len(empty_queue) == 4

    def test_max_tasks_zero(self, api_source, empty_queue):
        assert Transmitter(sources=[api_source]).push(empty_queue, max_tasks=0) == 0
        assert len(empty_queue) == 0

    def test_empty_transmitter(self, empty_queue):
        assert Transmitter().push(empty_queue) == 0

    def test_infinite_source_with_limit(self, infinite_gen_source, empty_queue):
        pushed = Transmitter(sources=[infinite_gen_source]).push(empty_queue, max_tasks=20)
        assert pushed == 20

    def test_logs_total(self, api_source, empty_queue, caplog):
        Transmitter(sources=[api_source]).push(empty_queue)
        assert "поставлено" in caplog.text.lower()
