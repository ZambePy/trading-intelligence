"""Interface abstrata base para provedores de dados de mercado."""

from abc import ABC, abstractmethod
from collections.abc import AsyncGenerator
from datetime import datetime
from typing import List, Optional

from trading_intelligence.market_data.schemas import Candle, Tick, TimeFrame


class MarketDataProvider(ABC):
    """Interface base que todo conector de dados (Tryd, Simulação, etc.) deve implementar."""

    @abstractmethod
    async def connect(self) -> bool:
        """Estabelece conexão com a fonte de dados."""
        pass

    @abstractmethod
    async def disconnect(self) -> None:
        """Encerra a conexão de forma segura."""
        pass

    @abstractmethod
    async def is_connected(self) -> bool:
        """Verifica o status atual da conexão."""
        pass

    @abstractmethod
    async def subscribe_candles(
        self, symbol: str, timeframe: TimeFrame
    ) -> AsyncGenerator[Candle, None]:
        """Assina e transmite candles em tempo real à medida que são finalizados/atualizados."""
        pass

    @abstractmethod
    async def subscribe_ticks(self, symbol: str) -> AsyncGenerator[Tick, None]:
        """Assina fluxo de negócios (tick-by-tick) em tempo real."""
        pass

    @abstractmethod
    async def get_historical_candles(
        self,
        symbol: str,
        timeframe: TimeFrame,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        limit: int = 500,
    ) -> List[Candle]:
        """Obtém lote de candles históricos ordenados cronologicamente."""
        pass
