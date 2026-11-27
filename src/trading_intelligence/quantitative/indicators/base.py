"""Modelos de saída e classes base para indicadores técnicos determinísticos."""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field

from trading_intelligence.market_data.schemas import Candle


class IndicatorOutput(BaseModel):
    """Resultado imutável gerado por um indicador técnico."""

    model_config = ConfigDict(frozen=True)

    indicator_name: str
    indicator_version: str
    symbol: str
    timeframe: str
    timestamp: datetime
    values: Dict[str, Optional[float]] = Field(..., description="Mapa chave/valor dos cálculos (ex: {'value': 45.2, 'upper': 50.0})")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Informações contextuais extras")


class BaseIndicator(ABC):
    """Classe base abstrata para todos os indicadores do motor quantitativo."""

    name: str
    version: str

    def __init__(self, **parameters: Any) -> None:
        self.parameters = parameters

    @abstractmethod
    def calculate(self, candles: List[Candle]) -> List[IndicatorOutput]:
        """Calcula o indicador para uma série temporal de candles de forma determinística."""
        pass

    @abstractmethod
    def calculate_latest(self, candles: List[Candle]) -> IndicatorOutput:
        """Calcula apenas o último valor do indicador (para tempo real)."""
        pass
