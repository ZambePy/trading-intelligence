"""Schemas Pydantic para estruturação de contexto e respostas do Claude Agent."""

from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from pydantic import BaseModel, ConfigDict, Field

from trading_intelligence.quantitative.signals.schemas import MarketRegime, SignalDirection


class RiskStatus(str, Enum):
    """Classificação do estado de risco pelo motor de risco."""

    NORMAL = "NORMAL"
    ELEVATED = "ELEVATED"
    CRITICAL_HALT = "CRITICAL_HALT"


class AgentStructuredResponse(BaseModel):
    """Resposta padronizada que o agente de IA deve obrigatoriamente produzir."""

    model_config = ConfigDict(frozen=True)

    asset: str = Field(..., description="Símbolo analisado")
    timeframe: str = Field(..., description="Timeframe considerado")
    market_condition: MarketRegime = Field(..., description="Regime identificado pelo motor quantitativo")
    recommendation_status: SignalDirection = Field(..., description="Recomendação situacional")
    risk_status: RiskStatus = Field(default=RiskStatus.NORMAL, description="Estado de risco")
    
    analysis: str = Field(..., description="Parecer analítico e contextual do agente Claude")
    key_observations: List[str] = Field(default_factory=list, description="Pontos de atenção destacados")
    
    indicators_considered: List[str] = Field(default_factory=list)
    data_timestamp: datetime = Field(..., description="Timestamp da última cotação utilizada")
    is_data_stale: bool = Field(default=False, description="Flag indicando se os dados estão atrasados")
    model_version: str = Field(default="claude-3-7-sonnet-20250219")
