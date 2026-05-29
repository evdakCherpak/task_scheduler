import asyncio

from src.domain.task import Task
from src.infra.logger import main_logger


class EmailHandler:
    task_type = "send_email"

    def __init__(self, delay: float = 0.1) -> None:
        self.delay = delay

    async def handle_task(self, task: Task) -> None:
        recipient = task.payload.get("to", "<unknown>")
        main_logger.info(f"EmailHandler: отправка письма на {recipient}")
        await asyncio.sleep(self.delay)
        main_logger.info(f"EmailHandler: письмо доставлено на {recipient}")
