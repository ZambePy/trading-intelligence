"""Motor de avaliação determinística de alinhamento de Médias Móveis."""

from datetime import datetime, timezone
from typing import List, Optional

from trading_intelligence.market_data.schemas import Candle
from trading_intelligence.quantitative.indicators.moving_averages import MovingAverageIndicator
from trading_intelligence.quantitative.signals.schemas import (
    MarketRegime,
    SignalDirection,
    SignalEvaluation,
)


class MovingAverageSignalEvaluator:
    """Avalia o alinhamento de médias (ex: 9, 20, 200) para determinar regime e sinal."""

    def __init__(self, ma_indicator: Optional[MovingAverageIndicator] = None) -> None:
        self.indicator = ma_indicator or MovingAverageIndicator(periods=[9, 20, 200])

    def evaluate(self, candles: List[Candle]) -> SignalEvaluation:
        """Avalia se as médias estão em tendência de alta, baixa ou consolidação."""
        if not candles or len(candles) < 20:
            return SignalEvaluation(
                symbol=candles[-1].symbol if candles else "UNKNOWN",
                timeframe=candles[-1].timeframe.value if candles else "5m",
                timestamp=candles[-1].timestamp if candles else datetime.now(timezone.utc),
                regime=MarketRegime.INSUFFICIENT_DATA,
                direction=SignalDirection.WAIT,
                confidence_score=0.0,
                reasons=["Quantidade insuficiente de candles para cálculo das médias."],
            )

        latest_output = self.indicator.calculate_latest(candles)
        last_candle = candles[-1]
        close_price = float(last_candle.close)

        ma_9 = latest_output.values.get("ma_9")
        ma_20 = latest_output.values.get("ma_20")
        ma_200 = latest_output.values.get("ma_200")

        reasons = []
        confidence = 0.5
        regime = MarketRegime.SIDEWAYS
        direction = SignalDirection.NEUTRAL

        # Se tivermos as médias de curto e médio prazo calculadas
        if ma_9 and ma_20:
            if close_price > ma_9 > ma_20:
                reasons.append("Preço acima da MM9 e MM9 acima da MM20 (Tendência de Alta de curto prazo).")
                confidence += 0.2
                regime = MarketRegime.BULLISH
                direction = SignalDirection.BUY
            elif close_price < ma_9 < ma_20:
                reasons.append("Preço abaixo da MM9 e MM9 abaixo da MM20 (Tendência de Baixa de curto prazo).")
                confidence += 0.2
                regime = MarketRegime.BEARISH
                direction = SignalDirection.SELL
            else:
                reasons.append("Preço cruzando entre médias curtas (Indefinição / Consolidação).")
                regime = MarketRegime.SIDEWAYS
                direction = SignalDirection.WAIT

        # Filtro de longo prazo com a MM200
        if ma_200 is not None:
            if close_price > ma_200:
                reasons.append(f"Preço ({close_price}) acima da MM200 ({ma_200}), confirmando viés altista de longo prazo.")
                if direction == SignalDirection.BUY:
                    confidence += 0.25
                elif direction == SignalDirection.SELL:
                    reasons.append("ALERTA: Venda contra a tendência principal da MM200.")
                    confidence -= 0.2
                    direction = SignalDirection.WAIT
            else:
                reasons.append(f"Preço ({close_price}) abaixo da MM200 ({ma_200}), confirmando viés baixista de longo prazo.")
                if direction == SignalDirection.SELL:
                    confidence += 0.25
                elif direction == SignalDirection.BUY:
                    reasons.append("ALERTA: Compra contra a tendência principal da MM200.")
                    confidence -= 0.2
                    direction = SignalDirection.WAIT
        else:
            reasons.append("Histórico insuficiente para cálculo da MM200 (necessários 200 candles).")

        confidence = max(0.0, min(1.0, confidence))

        return SignalEvaluation(
            symbol=last_candle.symbol,
            timeframe=last_candle.timeframe.value,
            timestamp=last_candle.timestamp,
            regime=regime,
            direction=direction,
            confidence_score=round(confidence, 2),
            reasons=reasons,
            indicators_snapshot={
                "moving_averages": {
                    "price": close_price,
                    "ma_9": ma_9 or 0.0,
                    "ma_20": ma_20 or 0.0,
                    "ma_200": ma_200 or 0.0,
                }
            },
            is_valid_for_entry=confidence >= 0.7,
        )
