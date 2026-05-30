import asyncio

from src.app.async_queue import AsyncTaskQueue
from src.app.async_transmitter import AsyncTransmitter
from src.app.handlers.setup_registry import handler_registry_setup
from src.app.sources_async.setup_registry import async_registry_setup
from src.delivery.cli_async import print_summary
from src.delivery.executor import Executor
from src.infra.logger import main_logger


async def main() -> None:
    main_logger.info("AsyncMain: запуск асинхронной платформы обработки задач")

    queue = AsyncTaskQueue(maxsize=50)
    handler_registry = handler_registry_setup()
    source_registry = async_registry_setup()
    transmitter = AsyncTransmitter(queue)

    transmitter.add_source(source_registry.get("file", filepath="fake_data/tasks.json"))
    transmitter.add_source(source_registry.get(
        "gen",
        count=5,
        task_type="send_email",
        description="Отправить письмо пользователю",
        priority=5,
        payload={"to": "boltozviak@example.com"},
    ))
    transmitter.add_source(source_registry.get("fake_api"))

    async with transmitter:
        async with Executor(queue, handler_registry, workers=3) as executor:
            await asyncio.gather(*transmitter.drains, return_exceptions=True)
            await executor.run()
            print_summary(executor.to_print)

    main_logger.info("AsyncMain: завершено")


if __name__ == "__main__":
    asyncio.run(main())
