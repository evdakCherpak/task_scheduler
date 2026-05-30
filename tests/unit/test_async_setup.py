from src.app.handlers.setup_registry import handler_registry_setup
from src.app.sources_async.api import AsyncAPITaskSource
from src.app.sources_async.file import AsyncFileTaskSource
from src.app.sources_async.gen import AsyncGenTaskSource
from src.app.sources_async.registry import AsyncSRCRegistry
from src.app.sources_async.setup_registry import async_registry_setup


class TestHandlerRegistrySetup:
    def test_registers_three_handlers(self):
        registry = handler_registry_setup()
        assert set(registry) == {"send_email", "send_notification", "recalc_stats"}


class TestAsyncSourcesRegistry:
    def test_registers_three_sources(self):
        registry = async_registry_setup()
        assert set(registry) == {"file", "gen", "fake_api"}

    def test_get_file_source(self):
        registry = async_registry_setup()
        src = registry.get("file", filepath="x.json")
        assert isinstance(src, AsyncFileTaskSource)

    def test_get_gen_source(self):
        registry = async_registry_setup()
        src = registry.get("gen", count=3, task_type="x", description="d", priority=5)
        assert isinstance(src, AsyncGenTaskSource)

    def test_get_api_source(self):
        registry = async_registry_setup()
        src = registry.get("fake_api")
        assert isinstance(src, AsyncAPITaskSource)

    def test_get_unknown_raises(self):
        registry = async_registry_setup()
        import pytest
        with pytest.raises(KeyError):
            registry.get("missing")

    def test_overwrite_warns(self, caplog):
        registry = AsyncSRCRegistry()
        registry.register("x", AsyncAPITaskSource)
        registry.register("x", AsyncAPITaskSource)
        assert "перезаписан" in caplog.text

    def test_contains(self):
        registry = async_registry_setup()
        assert "file" in registry
        assert "missing" not in registry
