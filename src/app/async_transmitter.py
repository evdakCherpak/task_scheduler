import asyncio

from src.app.async_queue import AsyncTaskQueue
from src.app.sources_async.source_protocol_async import AsyncSourceProtocol
from src.infra.logger import main_logger


class AsyncTransmitter:
    def __init__(self, queue: AsyncTaskQueue) -> None:
        self.queue = queue
        self.sources: list[AsyncSourceProtocol] = []
        self.drains: list[asyncio.Task] = []

    def add_source(self, source: AsyncSourceProtocol) -> None:
        self.sources.append(source)
        main_logger.debug(f"AsyncTransmitter: подключён {type(source).__name__}")

    async def __aenter__(self) -> "AsyncTransmitter":
        self.drains = [asyncio.create_task(self._drain(src)) for src in self.sources]
        main_logger.info(f"AsyncTransmitter: запущено {len(self.drains)} drain-корутин")
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        for task in self.drains:
            task.cancel()
        await asyncio.gather(*self.drains, return_exceptions=True)
        main_logger.info("AsyncTransmitter: drain-корутины остановлены")
        self.drains = []

    async def wait(self) -> None:
        """Дождаться нормального завершения всех drain-корутин.

        Имеет смысл если все источники конечные. С бесконечным источником
        будет висеть бесконечно.
        """
        if self.drains:
            await asyncio.gather(*self.drains, return_exceptions=True)

    async def _drain(self, source: AsyncSourceProtocol) -> None:
        name = type(source).__name__
        try:
            async for task in source.put_tasks():
                await self.queue.put(task)
            main_logger.debug(f"AsyncTransmitter: источник {name} исчерпан")
        except asyncio.CancelledError:
            main_logger.debug(f"AsyncTransmitter: drain {name} отменён")
            raise
        except Exception:
            main_logger.exception(f"AsyncTransmitter: drain {name} упал")
