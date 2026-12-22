import asyncio
from unittest.mock import AsyncMock, Mock

import pytest

from backend.app.services.cpu import CPUCollector


def test_initial_usage_is_none():
    collector = CPUCollector()

    assert collector.get_usage() is None


@pytest.mark.asyncio
async def test_initialize(monkeypatch):
    mock_cpu = Mock(side_effect=[0.0, 25.0])
    mock_sleep = AsyncMock()

    monkeypatch.setattr(
        "backend.app.services.cpu.psutil.cpu_percent",
        mock_cpu,
    )

    monkeypatch.setattr(
        "backend.app.services.cpu.asyncio.sleep",
        mock_sleep,
    )

    collector = CPUCollector()

    await collector.initialize()

    assert collector.get_usage() == 25.0
    assert mock_cpu.call_count == 2
    mock_sleep.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_collect(monkeypatch):
    mock_cpu = Mock(return_value=42.0)

    mock_sleep = AsyncMock(side_effect=[None, asyncio.CancelledError()])

    monkeypatch.setattr(
        "backend.app.services.cpu.psutil.cpu_percent",
        mock_cpu,
    )

    monkeypatch.setattr(
        "backend.app.services.cpu.asyncio.sleep",
        mock_sleep,
    )

    collector = CPUCollector()

    with pytest.raises(asyncio.CancelledError):
        await collector.collect()

    assert collector.get_usage() == 42.0
    mock_cpu.assert_called_once_with(interval=None)
