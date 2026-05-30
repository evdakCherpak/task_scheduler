from collections.abc import Iterator
from typing import Type

from src.app.sources_async.source_protocol_async import AsyncSourceProtocol
from src.infra.logger import main_logger

AsyncSourceFactory = Type[AsyncSourceProtocol]


class AsyncSRCRegistry:
    def __init__(self) -> None:
        self.registry: dict[str, AsyncSourceFactory] = {}

    def register(self, name: str, factory: AsyncSourceFactory) -> None:
        if name in self.registry:
            main_logger.warning(f"AsyncSRCRegistry: источник {name} перезаписан")
        self.registry[name] = factory
        main_logger.debug(f"AsyncSRCRegistry: зарегистрирован {name}")

    def get(self, name: str, **kwargs) -> AsyncSourceProtocol:
        if name not in self.registry:
            raise KeyError(f"Источник {name!r} не найден")
        return self.registry[name](**kwargs)

    def __contains__(self, name: str) -> bool:
        return name in self.registry

    def __iter__(self) -> Iterator[str]:
        return iter(self.registry)
