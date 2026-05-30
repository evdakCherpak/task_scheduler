import asyncio
import json
from collections.abc import AsyncIterator

from src.domain.task import Task
from src.infra.logger import main_logger


class AsyncFileTaskSource:
    def __init__(self, filepath: str) -> None:
        self.filepath = filepath

    async def put_tasks(self) -> AsyncIterator[Task]:
        main_logger.debug(f"AsyncFileTaskSource: чтение {self.filepath}")
        lines = await asyncio.to_thread(self.read_file)
        main_logger.debug(f"AsyncFileTaskSource: прочитано {len(lines)} строк")
        for line in lines:
            yield Task.from_dict(json.loads(line))

    def read_file(self) -> list[str]:
        lines = []
        with open(self.filepath, encoding="urf-8") as f:
            for line in f:
                line = line.strip()
                if line:
                    lines.append(line)
        return lines
