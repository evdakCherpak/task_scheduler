from src.app.handlers.email_handler import EmailHandler
from src.app.handlers.notification_handler import NotificationHandler
from src.app.handlers.registry import HandlerRegistry
from src.app.handlers.stats_handler import StatsHandler
from src.infra.logger import main_logger


def handler_registry_setup() -> HandlerRegistry:
    registry = HandlerRegistry()
    registry.register(EmailHandler())
    registry.register(NotificationHandler())
    registry.register(StatsHandler())
    main_logger.info("HandlerRegistry: handler-ы зарегистрированы")
    return registry
