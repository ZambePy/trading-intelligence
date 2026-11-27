"""Ponte Tryd -> Excel -> Python usando xlwings para conexão robusta à sessão do usuário."""

import time
import xlwings as xw


def test_xlwings_bridge():
    print("=" * 60)
    print("TRYD -> EXCEL -> PYTHON (VIA XLWINGS)")
    print("=" * 60)

    try:
        # Conecta à pasta tryd_feed.xlsx aberta na sessão ativa do Excel
        wb = xw.books['tryd_feed.xlsx']
        sheet = wb.sheets[0]
        print(f"[✓] Conectado ao arquivo aberto: {wb.name} (Aba: {sheet.name})")
    except Exception as e:
        print(f"[!] Tentando conectar ao primeiro livro aberto: {e}")
        try:
            wb = xw.books.active
            sheet = wb.sheets[0]
            print(f"[✓] Conectado ao livro ativo: {wb.name}")
        except Exception as e2:
            print(f"[X] Falha ao acoplar ao Excel: {e2}")
            return

    print("\nMonitorando cotação em tempo real por 10 segundos:")
    print("-" * 60)
    last_val = None
    for i in range(1, 11):
        val = sheet.range('A1').value
        if val != last_val:
            print(f"[{i:02d}s] [NOVO TICK TRYD] PETR4 Preço: R$ {val}")
            last_val = val
        else:
            print(f"[{i:02d}s] [TICK TRYD]      PETR4 Preço: R$ {val}")
        time.sleep(1)

    print("-" * 60)
    print("[✓] POC DE EXTRAÇÃO EM TEMPO REAL CONCLUÍDA COM SUCESSO!")


if __name__ == "__main__":
    test_xlwings_bridge()
