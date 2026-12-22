import asyncio

import psutil


class CPUCollector:
    def __init__(self):
        self._usage: float | None = None

    async def initialize(self):
        psutil.cpu_percent(interval=None)
        await asyncio.sleep(1)
        self._usage = psutil.cpu_percent(interval=None)

    async def collect(self):
        while True:
            await asyncio.sleep(1)
            self._usage = psutil.cpu_percent(interval=None)

    def get_usage(self):
        return self._usage
