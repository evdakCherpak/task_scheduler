import asyncio

from src.domain.task import Task
from src.infra.logger import main_logger


class StatsHandler:
    task_type = "recalc_stats"

    def __init__(self, delay: float = 0.2) -> None:
        self.delay = delay

    async def handle_task(self, task: Task) -> None:
        period = task.payload.get("period", "<unknown>")
        main_logger.info(f"StatsHandler: пересчёт статистики за {period}")
        await asyncio.sleep(self.delay)
