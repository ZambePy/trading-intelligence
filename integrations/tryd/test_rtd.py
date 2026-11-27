"""Script de Teste da POC - Conexão RTD com Tryd PRO."""

import time
import win32com.client
from win32com.client import DispatchWithEvents


class RTDUpdateEvent:
    def __init__(self):
        self.updated = False

    def OnUpdateNotify(self):
        self.updated = True


def test_tryd_rtd():
    print("=" * 60)
    print("TRYD PRO RTD TEST - PROVA DE CONCEITO")
    print("=" * 60)

    try:
        print("[1] Conectando ao ProgID: 'tryd.rtdserver'...")
        rtd = win32com.client.Dispatch("tryd.rtdserver")
        print("[✓] Servidor RTD instanciado com sucesso!")
    except Exception as e:
        print(f"[X] Erro ao instanciar 'tryd.rtdserver': {e}")
        return

    try:
        # Callback mock para o RTD Server
        class Callback:
            def UpdateNotify(self):
                pass
            @property
            def HeartbeatInterval(self):
                return 15000

        print("[2] Inicializando servidor RTD (ServerStart)...")
        rtd.ServerStart(Callback())
        print("[✓] ServerStart executado com sucesso!")

        # Tópicos com base no que o Tryd gerou:
        # =RTD("tryd.rtdserver";;"COT";"PETR4";"Ult")
        topics = {
            1: ("COT", "PETR4", "Ult"),
            2: ("COT", "PETR4", "Max"),
            3: ("COT", "PETR4", "Min"),
            4: ("COT", "PETR4", "Abert"),
            5: ("COT", "PETR4", "Hora"),
        }

        print("[3] Registrando tópicos de cotação para PETR4...")
        for topic_id, params in topics.items():
            val = rtd.ConnectData(topic_id, list(params), True)
            print(f"    - Subscrito: {params} -> Valor inicial retornado: {val}")

        print("\n[4] Escutando dados do Tryd por 10 segundos...")
        for i in range(10):
            time.sleep(1)
            # Solicita dados atualizados ao RTD
            data = rtd.RefreshData(10)
            if data and len(data) > 0:
                print(f"[{i+1}s] Dados recebidos do Tryd: {data}")
            else:
                print(f"[{i+1}s] Aguardando pulso de dados do Tryd...")

        print("\n[5] Desconectando tópicos...")
        for topic_id in topics.keys():
            rtd.DisconnectData(topic_id)
        rtd.ServerTerminate()
        print("[✓] Teste finalizado e desconectado com sucesso!")

    except Exception as e:
        print(f"[X] Erro durante comunicacao RTD: {e}")


if __name__ == "__main__":
    test_tryd_rtd()
