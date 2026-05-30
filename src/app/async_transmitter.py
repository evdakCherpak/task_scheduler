import asyncio

from src.app.async_queue import AsyncTaskQueue
from src.app.sources_async.source_protocol_async import AsyncSourceProtocol
from src.infra.logger import main_logger


class AsyncTransmitter:
    """на каждый источник своя корутина(drain)"""

    def __init__(self, queue: AsyncTaskQueue) -> None:
        self.queue = queue
        self.sources: list[AsyncSourceProtocol] = []
        self.drains: list[asyncio.Task] = []

    def add_source(self, source: AsyncSourceProtocol) -> None:
        self.sources.append(source)

    async def __aenter__(self) -> "AsyncTransmitter":
        self.drains = [asyncio.create_task(self.drain(src)) for src in self.sources]
        main_logger.info(f"AsyncTransmitter: запущено {len(self.drains)} drain-корутин")
        return self

    async def __aexit__(self, exc_type, exc, tb) -> None:
        for task in self.drains:
            task.cancel()
        await asyncio.gather(*self.drains, return_exceptions=True)
        self.drains = []

    async def drain(self, source: AsyncSourceProtocol) -> None:
        try:
            async for task in source.put_tasks():
                await self.queue.put(task)
        except asyncio.CancelledError:
            raise
        except Exception:
            main_logger.exception(f"AsyncTransmitter: drain {type(source).__name__} упал")
