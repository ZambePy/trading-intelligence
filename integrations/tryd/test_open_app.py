import os
import time
import xlwings as xw

def main():
    path = os.path.abspath("tryd_feed.xlsx")
    print(f"Abrindo workbook diretamente: {path}")
    
    # Inicia instância com xlwings
    app = xw.App(visible=True)
    wb = app.books.open(path)
    sheet = wb.sheets[0]
    
    print(f"Workbook aberto: {wb.name}")
    print("Aguardando atualizacao RTD...")
    for i in range(10):
        time.sleep(1)
        val = sheet.range("A1").value
        print(f"[{i+1}s] Valor A1: {val}")
        if val not in (None, -2146826246) and not str(val).startswith("-"):
            print(f"\n[✓] DADO COLETADO DO TRYD VIA EXCEL: R$ {val}")
            break
            
    wb.close()
    app.quit()

if __name__ == "__main__":
    main()
