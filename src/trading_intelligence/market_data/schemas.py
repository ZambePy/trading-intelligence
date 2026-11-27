"""Modelos canônicos e contratos imutáveis de dados de mercado."""

from datetime import datetime, timezone
from decimal import Decimal
from enum import Enum
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, field_validator


class TimeFrame(str, Enum):
    """Timeframes padronizados suportados pelo sistema."""

    M1 = "1m"
    M2 = "2m"
    M5 = "5m"
    M15 = "15m"
    M30 = "30m"
    H1 = "1h"
    D1 = "1d"


class MarketDataSource(str, Enum):
    """Origem dos dados ingeridos."""

    TRYD = "tryd"
    SIMULATION = "simulation"
    HISTORICAL_FILE = "historical_file"


class Candle(BaseModel):
    """Representação canônica de um candle (OHLCV)."""

    model_config = ConfigDict(frozen=True)

    symbol: str = Field(..., description="Código do ativo (ex: WINFUT, WDOFUT, PETR4)")
    timeframe: TimeFrame = Field(..., description="Timeframe do candle")
    timestamp: datetime = Field(..., description="Data/hora do candle em UTC")
    open: Decimal = Field(..., gt=0, description="Preço de abertura")
    high: Decimal = Field(..., gt=0, description="Preço máximo")
    low: Decimal = Field(..., gt=0, description="Preço mínimo")
    close: Decimal = Field(..., gt=0, description="Preço de fechamento")
    volume: int = Field(default=0, ge=0, description="Volume financeiro ou de contratos")
    trades_count: Optional[int] = Field(default=None, ge=0, description="Quantidade de negócios")
    source: MarketDataSource = Field(default=MarketDataSource.SIMULATION, description="Fonte dos dados")

    @field_validator("timestamp")
    @classmethod
    def ensure_utc(cls, v: datetime) -> datetime:
        """Garante que todo timestamp esteja no padrão timezone-aware UTC."""
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v.astimezone(timezone.utc)

    @field_validator("high")
    @classmethod
    def validate_high(cls, v: Decimal, info) -> Decimal:
        """Valida se o preço máximo é coerente com a abertura."""
        values = info.data
        if "open" in values and v < values["open"]:
            raise ValueError("High não pode ser menor que Open")
        return v

    @field_validator("low")
    @classmethod
    def validate_low(cls, v: Decimal, info) -> Decimal:
        """Valida se o preço mínimo é coerente com abertura e máxima."""
        values = info.data
        if "open" in values and v > values["open"]:
            raise ValueError("Low não pode ser maior que Open")
        if "high" in values and v > values["high"]:
            raise ValueError("Low não pode ser maior que High")
        return v


class Tick(BaseModel):
    """Representação de negócio em tempo real (Tick-by-Tick)."""

    model_config = ConfigDict(frozen=True)

    symbol: str
    timestamp: datetime
    price: Decimal = Field(..., gt=0)
    quantity: int = Field(..., gt=0)
    aggressor_side: Optional[str] = Field(default=None, description="BUY, SELL ou UNKNOWN")
    source: MarketDataSource = Field(default=MarketDataSource.SIMULATION)

    @field_validator("timestamp")
    @classmethod
    def ensure_utc(cls, v: datetime) -> datetime:
        if v.tzinfo is None:
            return v.replace(tzinfo=timezone.utc)
        return v.astimezone(timezone.utc)
