"""Script de ponte direta via automação de interface/leitura do Excel."""

import os
import win32com.client
import pythoncom

def read_excel_active():
    print("=" * 60)
    print("LEITURA DIRETA DO EXCEL ATIVO NA SUA TELA")
    print("=" * 60)
    
    # Inicializa COM para a thread
    pythoncom.CoInitialize()
    
    try:
        # Pega a instância do Excel que está rodando na sessão
        excel = win32com.client.GetActiveObject("Excel.Application")
        print(f"[✓] Conectado ao Excel em execução!")
        
        wb = excel.ActiveWorkbook
        sheet = wb.ActiveSheet
        print(f"[✓] Arquivo aberto: {wb.Name} | Aba: {sheet.Name}")
        
        # Lê os dados
        for i in range(1, 6):
            cell_val = sheet.Range("A1").Value
            cell_txt = sheet.Range("A1").Text
            print(f"[{i}s] Cotação Tryd capturada pelo Python: R$ {cell_txt} (Numérico: {cell_val})")
            import time
            time.sleep(1)
            
        print("\n[✓] SUCESSO! DADOS CAPTURADOS COM EXATIDÃO!")
        return True
    except Exception as e:
        print(f"[!] Erro via GetActiveObject: {e}")
        return False

if __name__ == "__main__":
    read_excel_active()
