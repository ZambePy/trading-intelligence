"""Testes unitários dos contratos de dados de mercado (Candle e Tick)."""

from datetime import datetime, timezone
from decimal import Decimal
import pytest
from pydantic import ValidationError

from trading_intelligence.market_data.schemas import Candle, MarketDataSource, Tick, TimeFrame


def test_candle_creation_valid():
    """Valida a criação de um candle matematicamente consistente."""
    candle = Candle(
        symbol="WINFUT",
        timeframe=TimeFrame.M5,
        timestamp=datetime(2026, 11, 27, 12, 0, tzinfo=timezone.utc),
        open=Decimal("125000.00"),
        high=Decimal("125200.00"),
        low=Decimal("124950.00"),
        close=Decimal("125150.00"),
        volume=1500,
        trades_count=320,
    )

    assert candle.symbol == "WINFUT"
    assert candle.high >= candle.open
    assert candle.low <= candle.open
    assert candle.high >= candle.close
    assert candle.source == MarketDataSource.SIMULATION


def test_candle_naive_datetime_converted_to_utc():
    """Valida se datetime ingênuo (sem tz) é automaticamente convertido para UTC."""
    naive_dt = datetime(2026, 11, 27, 12, 0)
    candle = Candle(
        symbol="PETR4",
        timeframe=TimeFrame.M1,
        timestamp=naive_dt,
        open=Decimal("38.50"),
        high=Decimal("38.90"),
        low=Decimal("38.40"),
        close=Decimal("38.75"),
        volume=10000,
    )

    assert candle.timestamp.tzinfo is not None
    assert candle.timestamp.tzinfo == timezone.utc


def test_candle_invalid_high_raises_error():
    """Valida que High não pode ser menor que Open."""
    with pytest.raises(ValidationError):
        Candle(
            symbol="WINFUT",
            timeframe=TimeFrame.M5,
            timestamp=datetime.now(timezone.utc),
            open=Decimal("125000.00"),
            high=Decimal("124000.00"),  # Inválido: menor que open
            low=Decimal("123900.00"),
            close=Decimal("124500.00"),
        )


def test_candle_invalid_low_raises_error():
    """Valida que Low não pode ser maior que Open."""
    with pytest.raises(ValidationError):
        Candle(
            symbol="WINFUT",
            timeframe=TimeFrame.M5,
            timestamp=datetime.now(timezone.utc),
            open=Decimal("125000.00"),
            high=Decimal("125500.00"),
            low=Decimal("125100.00"),  # Inválido: maior que open
            close=Decimal("125200.00"),
        )


def test_tick_creation_valid():
    """Valida a criação de um tick válido."""
    tick = Tick(
        symbol="WINFUT",
        timestamp=datetime.now(timezone.utc),
        price=Decimal("125050.00"),
        quantity=15,
        aggressor_side="BUY",
    )

    assert tick.symbol == "WINFUT"
    assert tick.price > 0
    assert tick.quantity == 15
