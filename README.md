# Task Scheduler

Учебный пет-проект: платформа фоновых задач на Python — синхронная (sync pipeline) и асинхронная (async pipeline) реализация.

## Sync pipeline

```
[Source]--put_tasks() -> [Transmitter]--push() -> [TaskQueue (heapq)]--iter() -> [CLI]
```

- Источник — реализация `TaskSourceProtocol` (`put_tasks() -> Iterator[Task]`). Файл, генератор, заглушка API. `@runtime_checkable Protocol` для runtime-проверки в реестре.
- `Transmitter` — берет по одному изкаждого источника по кругу, чтобы бесконечный источник не блокировал остальные. `push(queue, max_tasks=None)` сливает задачи в очередь.
- `TaskQueue` — приоритетная очередь на `heapq`. Фильтры (`filter_by_*`, `iter_pending`, `take`) — ленивые генераторы.
- `CLI` — вывод примера очереди с фильтрами.

Запуск: `uv run python -m src.main`

## Async pipeline

```
[AsyncSource] -> drain() -> [AsyncTaskQueue]──get -> [Executor] -> dispatch() -> [Handler]
                            (PriorityQueue)            │ │                       │
                                                       │ └── to_print: list[Task]┘
                                                       V
                                                [HandlerRegistry]
                                                (by task_type)
```

- `AsyncTaskQueue` — обёртка над `asyncio.PriorityQueue`. `maxsize` даёт естественную обеспечивает обратное давление. Реализованы `task_done`/`join` для учета обработки задач
- `AsyncTransmitter` — на каждый источник своя корутина(drain)
- `TaskHandlerProtocol` — async-контракт `task_type` + `handle_task`. Реализации: `EmailHandler`, `NotificationHandler`, `StatsHandler` — заглушки
- `HandlerRegistry` — реестр обработчиков по `task_type`
- `Executor` — n воркеров разбирают очередь, диспатчат на handler из реестра, обновляют статус задачи, накапливают в `to_print`. `run()` ждёт `queue.join()` — все put сбалансированы task_done
- `print_summary` в cli_async — итоговая сводка: разбивка по статусам, типам, список FAILED.

Запуск: `uv run python -m src.main_async`

## Структура

```
src/
├── domain/
│   ├── task.py             # Модель задачи(Task) и дескрипторы
│   ├── task_descriptors.py
│   └── exceptions.py       # Иерархия исключений
├── app/
│   ├── queue.py            # sync TaskQueue + TaskIterator + ленивые фильтры
│   ├── transmitter.py      # sync Transmitter
│   ├── async_queue.py      # async AsyncTaskQueue (PriorityQueue)
│   ├── async_transmitter.py  # async AsyncTransmitter
│   ├── sources/            # sync sources: File, Gen, API, SRCRegistry
│   ├── sources_async/
│   └── handlers/           # TaskHandlerProtocol + EmailHandler, NotificationHandler, StatsHandler + HandlerRegistry
├── delivery/
│   ├── cli.py              # вывод задач из sync-очереди
│   ├── cli_async.py        # вывод задач для async pipeline
│   └── executor.py         # async Executor (workers, dispatch, to_print)
├── infra/
│   ├── config.py           # dictConfig для логгера
│   └── logger.py
├── main.py                 # sync entrypoint
└── main_async.py           # async entrypoint

tests/unit/                 # pytest + pytest-asyncio
fake_data/tasks.json        # JSONL для FileTaskSource
```

## Тесты

```bash
uv run pytest tests/ -v
uv run pytest tests/ --cov=src --cov-report=term-missing
```
