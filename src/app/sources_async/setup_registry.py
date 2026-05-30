from src.app.sources_async.api import AsyncAPITaskSource
from src.app.sources_async.file import AsyncFileTaskSource
from src.app.sources_async.gen import AsyncGenTaskSource
from src.app.sources_async.registry import AsyncSRCRegistry
from src.infra.logger import main_logger


def async_registry_setup() -> AsyncSRCRegistry:
    registry = AsyncSRCRegistry()
    registry.register("file", AsyncFileTaskSource)
    registry.register("gen", AsyncGenTaskSource)
    registry.register("fake_api", AsyncAPITaskSource)
    main_logger.info("AsyncSRCRegistry: источники file, gen, fake_api зарегистрированы")
    return registry
