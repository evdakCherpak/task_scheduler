import asyncio

from src.domain.task import Task
from src.infra.logger import main_logger


class NotificationHandler:
    task_type = "send_notification"

    def __init__(self, delay: float = 0.05) -> None:
        self.delay = delay

    async def handle_task(self, task: Task) -> None:
        user_id = task.payload.get("user_id", "<unknown>")
        message = task.payload.get("message", "")
        main_logger.info(f"NotificationHandler: уведомление user={user_id} message={message!r}")
        await asyncio.sleep(self.delay)
