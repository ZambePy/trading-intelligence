"""Testes unitários para o indicador e avaliador de Médias Móveis."""

from datetime import datetime, timezone
from decimal import Decimal
import pytest

from trading_intelligence.market_data.schemas import Candle, TimeFrame
from trading_intelligence.quantitative.indicators.moving_averages import (
    MovingAverageIndicator,
    MovingAverageType,
)
from trading_intelligence.quantitative.signals.evaluator import MovingAverageSignalEvaluator
from trading_intelligence.quantitative.signals.schemas import MarketRegime, SignalDirection


def create_dummy_candles(n: int, start_price: float = 100.0, trend: float = 0.5):
    """Cria lista de candles com tendência definida."""
    candles = []
    price = start_price
    for i in range(n):
        price += trend
        candles.append(
            Candle(
                symbol="WINFUT",
                timeframe=TimeFrame.M5,
                timestamp=datetime(2026, 11, 27, 9, 0, tzinfo=timezone.utc),
                open=Decimal(str(round(price - 0.2, 2))),
                high=Decimal(str(round(price + 0.5, 2))),
                low=Decimal(str(round(price - 0.5, 2))),
                close=Decimal(str(round(price, 2))),
                volume=1000,
            )
        )
    return candles


def test_ma_calculation():
    """Valida cálculo de MM9, MM20 e MM200."""
    indicator = MovingAverageIndicator(periods=[9, 20, 200], ma_type=MovingAverageType.SMA)
    candles = create_dummy_candles(210, start_price=100.0, trend=1.0)

    results = indicator.calculate(candles)
    assert len(results) == 210

    latest = results[-1]
    assert latest.values["ma_9"] is not None
    assert latest.values["ma_20"] is not None
    assert latest.values["ma_200"] is not None
    # Em tendência de alta constante, MM9 > MM20 > MM200
    assert latest.values["ma_9"] > latest.values["ma_20"] > latest.values["ma_200"]


def test_evaluator_bullish_alignment():
    """Valida detecção de regime BULLISH com médias alinhadas."""
    evaluator = MovingAverageSignalEvaluator()
    candles = create_dummy_candles(210, start_price=100.0, trend=1.0)

    signal = evaluator.evaluate(candles)
    assert signal.regime == MarketRegime.BULLISH
    assert signal.direction == SignalDirection.BUY
    assert signal.confidence_score >= 0.7
    assert signal.is_valid_for_entry is True
