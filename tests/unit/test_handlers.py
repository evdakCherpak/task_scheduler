import pytest

from src.delivery.handlers.email_handler import EmailHandler
from src.delivery.handlers.notification_handler import NotificationHandler
from src.delivery.handlers.registry import HandlerRegistry
from src.delivery.handlers.stats_handler import StatsHandler
from src.domain.exceptions import HandlerNotFoundError
from src.domain.handler_protocol import TaskHandlerProtocol
from src.domain.task import Task


class NotAHandler:
    ...


class TestHandlerProtocol:
    def test_email_satisfies_protocol(self):
        assert isinstance(EmailHandler(), TaskHandlerProtocol)

    def test_notification_satisfies_protocol(self):
        assert isinstance(NotificationHandler(), TaskHandlerProtocol)

    def test_stats_satisfies_protocol(self):
        assert isinstance(StatsHandler(), TaskHandlerProtocol)

    def test_random_class_does_not_satisfy(self):
        assert not isinstance(NotAHandler(), TaskHandlerProtocol)


class TestHandlerRegistry:
    def test_register_and_get(self):
        registry = HandlerRegistry()
        handler = EmailHandler()
        registry.register(handler)
        assert registry.get("send_email") is handler

    def test_get_unknown_raises(self):
        registry = HandlerRegistry()
        with pytest.raises(HandlerNotFoundError, match="send_email"):
            registry.get("send_email")

    def test_contains(self):
        registry = HandlerRegistry()
        registry.register(EmailHandler())
        assert "send_email" in registry
        assert "missing" not in registry

    def test_iter_returns_task_types(self):
        registry = HandlerRegistry()
        registry.register(EmailHandler())
        registry.register(StatsHandler())
        assert set(registry) == {"send_email", "recalc_stats"}

    def test_len(self):
        registry = HandlerRegistry()
        registry.register(EmailHandler())
        registry.register(NotificationHandler())
        assert len(registry) == 2

    def test_register_invalid_raises(self):
        registry = HandlerRegistry()
        with pytest.raises(TypeError, match="не реализует"):
            registry.register(NotAHandler())

    def test_register_overwrite_warns(self, caplog):
        registry = HandlerRegistry()
        registry.register(EmailHandler())
        registry.register(EmailHandler())
        assert "перезаписан" in caplog.text


class TestEmailHandler:
    async def test_handle_task_completes(self):
        handler = EmailHandler(delay=0.0)
        task = Task(task_type="send_email", description="desc", priority=5,
                    payload={"to": "user@example.com"})
        await handler.handle_task(task)

    async def test_handle_task_logs_recipient(self, caplog):
        handler = EmailHandler(delay=0.0)
        task = Task(task_type="send_email", description="desc", priority=5,
                    payload={"to": "user@example.com"})
        await handler.handle_task(task)
        assert "user@example.com" in caplog.text


class TestNotificationHandler:
    async def test_handle_task_completes(self):
        handler = NotificationHandler(delay=0.0)
        task = Task(task_type="send_notification", description="desc", priority=5,
                    payload={"user_id": 42, "message": "hi"})
        await handler.handle_task(task)


class TestStatsHandler:
    async def test_handle_task_completes(self):
        handler = StatsHandler(delay=0.0)
        task = Task(task_type="recalc_stats", description="desc", priority=5,
                    payload={"period": "Q1"})
        await handler.handle_task(task)
