from src.app.queue import TaskQueue
from src.app.sources.setup_registry import registry_setup
from src.app.transmitter import Transmitter
from src.delivery.cli import CLI
from src.infra.logger import main_logger


def main() -> None:
    main_logger.info("Запуск платформы обработки задач")

    registry = registry_setup()
    transmitter = Transmitter()
    queue = TaskQueue()

    main_logger.debug("Подключение источников к transmitter")
    transmitter.add_source(registry.get("file", filepath="fake_data/tasks.json"))
    transmitter.add_source(registry.get(
        "gen",
        count=5,
        task_type="send_email",
        description="Отправить письмо пользователю",
        priority=5,
        payload={"to": "boltozviak@example.com"},
    ))
    transmitter.add_source(registry.get("fake_api"))

    transmitter.push(queue)

    cli = CLI(queue)
    cli.run()


if __name__ == "__main__":
    main()
