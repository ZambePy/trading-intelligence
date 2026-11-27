"""Implementação de Indicador de Médias Móveis (SMA/EMA) parametrizável."""

from decimal import Decimal
from enum import Enum
from typing import Any, List
import numpy as np

from trading_intelligence.market_data.schemas import Candle
from trading_intelligence.quantitative.indicators.base import BaseIndicator, IndicatorOutput


class MovingAverageType(str, Enum):
    SMA = "SMA"  # Simples
    EMA = "EMA"  # Exponencial


class MovingAverageIndicator(BaseIndicator):
    """Calculador determinístico de Médias Móveis com períodos dinâmicos."""

    name = "moving_averages"
    version = "1.0.0"

    def __init__(
        self,
        periods: List[int] = [9, 20, 200],
        ma_type: MovingAverageType = MovingAverageType.EMA,
    ) -> None:
        super().__init__(periods=periods, ma_type=ma_type)
        self.periods = sorted(periods)
        self.ma_type = ma_type

    def _calculate_series(self, prices: np.ndarray, period: int) -> np.ndarray:
        """Calcula SMA ou EMA de forma vetorizada com NumPy."""
        if len(prices) < period:
            return np.full_like(prices, fill_value=np.nan)

        if self.ma_type == MovingAverageType.SMA:
            weights = np.ones(period) / period
            # Convolução para média móvel simples
            sma = np.convolve(prices, weights, mode="valid")
            # Preenche o início com NaN
            padding = np.full(period - 1, np.nan)
            return np.concatenate((padding, sma))

        elif self.ma_type == MovingAverageType.EMA:
            alpha = 2.0 / (period + 1.0)
            ema = np.empty_like(prices)
            # Inicia EMA com a média dos primeiros N períodos
            ema[: period - 1] = np.nan
            ema[period - 1] = np.mean(prices[:period])
            for i in range(period, len(prices)):
                ema[i] = (prices[i] * alpha) + (ema[i - 1] * (1.0 - alpha))
            return ema

        return np.full_like(prices, fill_value=np.nan)

    def calculate(self, candles: List[Candle]) -> List[IndicatorOutput]:
        """Calcula todas as médias móveis configuradas para a lista de candles."""
        if not candles:
            return []

        closes = np.array([float(c.close) for c in candles], dtype=np.float64)
        calculated_mas = {p: self._calculate_series(closes, p) for p in self.periods}

        outputs: List[IndicatorOutput] = []
        for i, candle in enumerate(candles):
            values = {}
            for p in self.periods:
                val = calculated_mas[p][i]
                values[f"ma_{p}"] = round(float(val), 2) if not np.isnan(val) else None

            outputs.append(
                IndicatorOutput(
                    indicator_name=self.name,
                    indicator_version=self.version,
                    symbol=candle.symbol,
                    timeframe=str(candle.timeframe.value),
                    timestamp=candle.timestamp,
                    values=values,
                    metadata={"ma_type": self.ma_type.value, "periods": self.periods},
                )
            )

        return outputs

    def calculate_latest(self, candles: List[Candle]) -> IndicatorOutput:
        """Calcula o valor do último candle."""
        all_results = self.calculate(candles)
        if not all_results:
            raise ValueError("Não há candles suficientes para calcular o indicador.")
        return all_results[-1]
