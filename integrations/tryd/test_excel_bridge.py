"""Captura a janela interativa do Excel registrada na ROT do Windows."""

import time
import win32com.client


def monitor_live():
    print("=" * 65)
    print("CONECTANDO AO EXCEL INTERATIVO DA SUA ÁREA DE TRABALHO...")
    print("=" * 65)

    try:
        # Pega a instância do Excel que está na tela (ROT - Running Object Table)
        excel = win32com.client.GetActiveObject("Excel.Application")
        wb = excel.ActiveWorkbook
        sheet = wb.ActiveSheet
        print(f"[✓] Conectado ao Excel visível na sua tela!")
        print(f"[✓] Arquivo: {wb.Name} | Aba: {sheet.Name}")
    except Exception as e:
        print(f"[X] Erro ao obter Excel ativo: {e}")
        return

    print("\nLendo cotação ao vivo por 5 segundos:")
    for i in range(1, 6):
        val = sheet.Range("A1").Value
        txt = sheet.Range("A1").Text
        print(f"[{i}s] Cotação Tryd capturada no Python: R$ {txt} (Valor: {val})")
        time.sleep(1)

    print("\n[✓] SUCESSO ABSOLUTO! Cotação do Tryd capturada pelo Python!")


if __name__ == "__main__":
    monitor_live()
