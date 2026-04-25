# Task Scheduler

Учебный пет-проект: in-memory обработка фоновых задач на Python с приоритетной очередью, ленивыми фильтрами и подключаемыми источниками.

## Модули

- **Источник** — реализация `TaskSourceProtocol` (`put_tasks() -> Iterator[Task]`). Источники не связаны наследованием, проверка контракта через `@runtime_checkable Protocol`.
- **Transmitter** — подключает источники к очереди. `iter_tasks()` берёт по одной задаче из каждого источника, чтобы бесконечный источник не блокировал остальные. `push(queue, max_tasks=None)` сливает задачи в очередь.
- **TaskQueue** — приоритетная очередь на `heapq` с FIFO внутри одного приоритета. `__iter__` делает снимок → можно обходить повторно. Фильтры (`filter_by_*`, `iter_pending`, `take`) — ленивые генераторы.
- **CLI** — потребитель очереди с примерами фильтров.

## Структура

```
src/
├── domain/                 # Чистая модель, без IO
│   ├── task.py             # Task + TaskStatus, дескрипторы и computed properties
│   ├── task_descriptors.py # Дескрипторы валидации полей Task
│   ├── exceptions.py       # Иерархия TaskError
│   └── source_protocol.py  # TaskSourceProtocol (Protocol + runtime_checkable)
├── app/                    # Прикладной слой
│   ├── transmitter.py      # Сборка задач из каждого источника + push в очередь
│   ├── queue.py            # TaskQueue (heapq) + TaskIterator + ленивые фильтры
│   └── sources/            # Конкретные источники + реестр фабрик
│       ├── registry.py
│       ├── setup_registry.py
│       ├── file_source.py
│       ├── gen_source.py   # Поддерживает infinite=True
│       └── api_source.py
├── delivery/
│   └── cli.py              # Демонстрация повторного обхода и цепочек фильтров
├── infra/
│   ├── config.py           # dictConfig для логгера
│   └── logger.py           # main_logger
└── main.py                 # source → transmitter → queue → cli

tests/unit/                 # pytest, фикстуры в conftest.py
fake_data/tasks.json        # JSONL для FileTaskSource
logs/                       # Логи (создаются при запуске)
```

## Установка и запуск

```bash
uv sync
uv run python -m src.main
```

Ожидается файл `fake_data/tasks.json` в формате JSONL (одна строка — один JSON с полями `task_type`, `description`, `priority`, `payload`).

## Тесты

```bash
uv run pytest tests/ -v
uv run pytest tests/ --cov=src --cov-report=term-missing
```
