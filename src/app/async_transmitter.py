


class AsyncTransmitter:
    def add_source(self, source) -> None:
        ...

    async def __aenter__(self):
        ...

    async def __aexit__(self, exc_type, exc, tb):
        ...
