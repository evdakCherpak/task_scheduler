import pytest
from src.app.transmitter import Transmitter
from src.domain.task import Task


class WithoutPutTasks:
    ...


class TestTransmitter:
    def test_add_source_and_iter_tasks(self, api_source):
        transmitter = Transmitter()
        transmitter.add_source(api_source)
        tasks = list(transmitter.iter_tasks())
        assert len(tasks) == 3
        assert all(isinstance(t, Task) for t in tasks)

    def test_iter_tasks_from_multiple_sources(self, api_source, gen_source):
        transmitter = Transmitter()
        transmitter.add_source(api_source)
        transmitter.add_source(gen_source)
        tasks = list(transmitter.iter_tasks())
        assert len(tasks) == 3 + 10

    def test_iter_tasks_invalid_source_raises(self):
        transmitter = Transmitter()
        transmitter.add_source(WithoutPutTasks())
        with pytest.raises(AttributeError):
            list(transmitter.iter_tasks())

    def test_init_with_sources(self, api_source):
        transmitter = Transmitter(sources=[api_source])
        tasks = list(transmitter.iter_tasks())
        assert len(tasks) == 3

    def test_init_with_none_sources(self):
        transmitter = Transmitter(sources=None)
        assert list(transmitter.iter_tasks()) == []
