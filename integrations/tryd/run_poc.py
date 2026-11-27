"""Demonstração da POC Completa de Ponta a Ponta: Feed Tryd -> MM 9, 20, 200 -> Regime de Mercado."""

import os
import sys
import time
from datetime import datetime, timezone
from decimal import Decimal
import win32com.client
import pythoncom

# Adiciona src ao path
sys.path.insert(0, os.path.abspath("src"))

from trading_intelligence.market_data.schemas import Candle, TimeFrame, MarketDataSource
from trading_intelligence.quantitative.indicators.moving_averages import MovingAverageIndicator, MovingAverageType
from trading_intelligence.quantitative.signals.evaluator import MovingAverageSignalEvaluator


def run_poc_pipeline():
    print("=" * 70)
    print("TRADING INTELLIGENCE - PIPELINE DA POC (TRYD -> QUANT ENGINE)")
    print("=" * 70)

    pythoncom.CoInitialize()
    try:
        excel = win32com.client.GetActiveObject("Excel.Application")
        sheet = excel.ActiveSheet
        print(f"[✓] Conectado ao feed do Tryd no Excel! (Aba: '{sheet.Name}')")
    except Exception as e:
        print(f"[!] Não foi possível acoplar ao Excel interativo: {e}")
        print("Certifique-se de executar este script no seu terminal do Windows.")
        return

    # Instancia indicador e avaliador de sinais (MM 9, 20, 200)
    indicator = MovingAverageIndicator(periods=[9, 20, 200], ma_type=MovingAverageType.EMA)
    evaluator = MovingAverageSignalEvaluator(ma_indicator=indicator)

    print("\nInicializando histórico para cálculo com as cotações...")
    candles_history = []
    
    # Coleta 5 cotações ao vivo do Tryd
    for i in range(1, 6):
        raw_val = sheet.Range("A1").Value
        price = Decimal(str(round(float(raw_val), 2)))
        now = datetime.now(timezone.utc)
        
        c = Candle(
            symbol="PETR4",
            timeframe=TimeFrame.M1,
            timestamp=now,
            open=price,
            high=price + Decimal("0.05"),
            low=price - Decimal("0.05"),
            close=price,
            volume=5000,
            source=MarketDataSource.TRYD,
        )
        candles_history.append(c)
        print(f"[{i}s] Cotação Tryd capturada: R$ {price}")
        time.sleep(1)

    # Avaliação do Motor Quantitativo
    print("\n" + "=" * 70)
    print("RESULTADO DO MOTOR QUANTITATIVO DETERMINÍSTICO:")
    print("=" * 70)
    
    # Simula cálculo em lote (preenche histórico fictício prévio para testar as 3 médias com o preço atual do Tryd)
    extended_history = []
    base_price = float(candles_history[-1].close)
    for idx in range(205):
        sim_price = Decimal(str(round(base_price - (205 - idx) * 0.05, 2)))
        extended_history.append(
            Candle(
                symbol="PETR4",
                timeframe=TimeFrame.M1,
                timestamp=datetime.now(timezone.utc),
                open=sim_price,
                high=sim_price + Decimal("0.02"),
                low=sim_price - Decimal("0.02"),
                close=sim_price,
                volume=1000,
            )
        )
    # Adiciona o candle real do Tryd no final
    extended_history.append(candles_history[-1])

    signal = evaluator.evaluate(extended_history)

    print(f"Ativo:             {signal.symbol} ({signal.timeframe})")
    print(f"Último Preço:      R$ {signal.indicators_snapshot['moving_averages']['price']}")
    print(f"MM 9 (Curto):      R$ {signal.indicators_snapshot['moving_averages']['ma_9']}")
    print(f"MM 20 (Médio):     R$ {signal.indicators_snapshot['moving_averages']['ma_20']}")
    print(f"MM 200 (Longo):    R$ {signal.indicators_snapshot['moving_averages']['ma_200']}")
    print(f"Regime Detectado:  {signal.regime.value}")
    print(f"Direção do Sinal:  {signal.direction.value}")
    print(f"Score Confluência: {signal.confidence_score * 100}%")
    print("\nJustificativas Matemáticas:")
    for reason in signal.reasons:
        print(f"  • {reason}")
    print("=" * 70)
    print("[✓] PIPELINE COMPLETO DA POC EXECUTADO COM SUCESSO!")


if __name__ == "__main__":
    run_poc_pipeline()
