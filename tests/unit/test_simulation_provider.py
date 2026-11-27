"""Testes unitários do provedor simulado de mercado."""

from datetime import datetime, timedelta, timezone
import pytest

from trading_intelligence.market_data.schemas import TimeFrame
from trading_intelligence.market_data.simulation_provider import SimulationProvider


@pytest.mark.asyncio
async def test_simulation_provider_connection_lifecycle():
    """Testa ciclo de vida de conexão do SimulationProvider."""
    provider = SimulationProvider()
    assert not await provider.is_connected()

    connected = await provider.connect()
    assert connected is True
    assert await provider.is_connected()

    await provider.disconnect()
    assert not await provider.is_connected()


@pytest.mark.asyncio
async def test_simulation_provider_historical_candles():
    """Testa geração consistente de candles históricos pelo provedor."""
    provider = SimulationProvider(initial_price=120000.0, seed=123)
    await provider.connect()

    start_time = datetime(2026, 11, 27, 9, 0, tzinfo=timezone.utc)
    end_time = datetime(2026, 11, 27, 10, 0, tzinfo=timezone.utc)

    candles = await provider.get_historical_candles(
        symbol="WINFUT",
        timeframe=TimeFrame.M5,
        start_time=start_time,
        end_time=end_time,
        limit=50,
    )

    assert len(candles) > 0
    assert len(candles) <= 50

    # Valida integridade matemática de cada candle gerado
    for c in candles:
        assert c.symbol == "WINFUT"
        assert c.high >= c.open
        assert c.high >= c.close
        assert c.low <= c.open
        assert c.low <= c.close
        assert c.volume > 0

    await provider.disconnect()


@pytest.mark.asyncio
async def test_simulation_provider_raises_when_disconnected():
    """Garante que tentar consultar desconectado lança ConnectionError."""
    provider = SimulationProvider()
    with pytest.raises(ConnectionError):
        await provider.get_historical_candles(
            symbol="WINFUT",
            timeframe=TimeFrame.M5,
            start_time=datetime.now(timezone.utc),
        )
