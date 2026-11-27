"""Provedor simulado de dados de mercado para testes e backtesting."""

import asyncio
from collections.abc import AsyncGenerator
from datetime import datetime, timedelta, timezone
from decimal import Decimal
import random
from typing import List, Optional

from trading_intelligence.market_data.base import MarketDataProvider
from trading_intelligence.market_data.schemas import Candle, MarketDataSource, Tick, TimeFrame


class SimulationProvider(MarketDataProvider):
    """Implementação simulada de provedor de mercado para desenvolvimento e validação."""

    def __init__(self, initial_price: float = 125000.0, seed: Optional[int] = 42) -> None:
        self._connected = False
        self._current_price = Decimal(str(initial_price))
        if seed is not None:
            random.seed(seed)

    async def connect(self) -> bool:
        self._connected = True
        return True

    async def disconnect(self) -> None:
        self._connected = False

    async def is_connected(self) -> bool:
        return self._connected

    def _generate_synthetic_candle(
        self,
        symbol: str,
        timeframe: TimeFrame,
        timestamp: datetime,
        base_price: Decimal,
        volatility: float = 50.0,
    ) -> Candle:
        """Gera um candle sintético consistente matematicamente."""
        delta1 = Decimal(str(round(random.uniform(-volatility, volatility), 2)))
        delta2 = Decimal(str(round(random.uniform(-volatility, volatility), 2)))

        open_p = base_price
        close_p = max(Decimal("1.0"), open_p + delta1)
        
        # Garante que High seja o maior e Low o menor
        raw_max = max(open_p, close_p)
        raw_min = min(open_p, close_p)
        
        high_p = raw_max + Decimal(str(round(random.uniform(0.0, volatility / 2), 2)))
        low_p = max(Decimal("0.5"), raw_min - Decimal(str(round(random.uniform(0.0, volatility / 2), 2))))

        volume = random.randint(100, 5000)
        trades = random.randint(50, 1000)

        return Candle(
            symbol=symbol,
            timeframe=timeframe,
            timestamp=timestamp,
            open=open_p,
            high=high_p,
            low=low_p,
            close=close_p,
            volume=volume,
            trades_count=trades,
            source=MarketDataSource.SIMULATION,
        )

    async def get_historical_candles(
        self,
        symbol: str,
        timeframe: TimeFrame,
        start_time: datetime,
        end_time: Optional[datetime] = None,
        limit: int = 500,
    ) -> List[Candle]:
        if not self._connected:
            raise ConnectionError("SimulationProvider não está conectado.")

        if end_time is None:
            end_time = datetime.now(timezone.utc)

        # Mapeamento simples de delta por timeframe
        minutes_map = {
            TimeFrame.M1: 1,
            TimeFrame.M2: 2,
            TimeFrame.M5: 5,
            TimeFrame.M15: 15,
            TimeFrame.M30: 30,
            TimeFrame.H1: 60,
            TimeFrame.D1: 1440,
        }
        step = timedelta(minutes=minutes_map.get(timeframe, 5))

        candles: List[Candle] = []
        current_time = start_time
        current_price = self._current_price

        while current_time <= end_time and len(candles) < limit:
            c = self._generate_synthetic_candle(symbol, timeframe, current_time, current_price)
            candles.append(c)
            current_price = c.close
            current_time += step

        self._current_price = current_price
        return candles

    async def subscribe_candles(
        self, symbol: str, timeframe: TimeFrame
    ) -> AsyncGenerator[Candle, None]:
        if not self._connected:
            raise ConnectionError("SimulationProvider não está conectado.")

        while self._connected:
            now = datetime.now(timezone.utc)
            candle = self._generate_synthetic_candle(
                symbol, timeframe, now, self._current_price
            )
            self._current_price = candle.close
            yield candle
            await asyncio.sleep(1.0)  # Emite 1 candle a cada segundo na simulação

    async def subscribe_ticks(self, symbol: str) -> AsyncGenerator[Tick, None]:
        if not self._connected:
            raise ConnectionError("SimulationProvider não está conectado.")

        while self._connected:
            delta = Decimal(str(round(random.uniform(-5.0, 5.0), 2)))
            self._current_price = max(Decimal("1.0"), self._current_price + delta)
            yield Tick(
                symbol=symbol,
                timestamp=datetime.now(timezone.utc),
                price=self._current_price,
                quantity=random.choice([5, 10, 25, 50, 100]),
                aggressor_side=random.choice(["BUY", "SELL"]),
                source=MarketDataSource.SIMULATION,
            )
            await asyncio.sleep(0.2)
