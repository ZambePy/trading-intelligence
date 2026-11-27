"""Schemas para avaliação de regimes de mercado e sinais operacionais."""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field


class MarketRegime(str, Enum):
    """Regimes de mercado identificados pelo motor quantitativo."""

    BULLISH = "BULLISH"
    BEARISH = "BEARISH"
    SIDEWAYS = "SIDEWAYS"
    HIGH_VOLATILITY = "HIGH_VOLATILITY"
    LOW_LIQUIDITY = "LOW_LIQUIDITY"
    CONFLICTING_SIGNALS = "CONFLICTING_SIGNALS"
    INSUFFICIENT_DATA = "INSUFFICIENT_DATA"


class SignalDirection(str, Enum):
    """Direção sugerida pela conjunção dos indicadores."""

    BUY = "BUY"
    SELL = "SELL"
    NEUTRAL = "NEUTRAL"
    WAIT = "WAIT"


class SignalEvaluation(BaseModel):
    """Resultado formal do motor de sinais para consumo pelo agente de IA e dashboard."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    timeframe: str
    timestamp: datetime
    regime: MarketRegime
    direction: SignalDirection
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Nível de confluência entre 0 e 1")
    reasons: List[str] = Field(default_factory=list, description="Lista de fatos que justificam a avaliação")
    indicators_snapshot: Dict[str, Dict[str, float]] = Field(default_factory=dict)
    is_valid_for_entry: bool = Field(default=False)
