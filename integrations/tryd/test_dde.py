"""Script de Teste DDE para o Tryd PRO."""

import win32ui
import dde


def test_tryd_dde():
    print("=" * 60)
    print("TRYD PRO DDE TEST - PROVA DE CONCEITO")
    print("=" * 60)

    server = dde.CreateServer()
    server.Create("PythonDDEClient")

    conversation = dde.CreateConversation(server)

    services_to_try = ["tryd", "TRYD", "Tryd"]
    topics_to_try = ["COT", "cot", "PETR4"]

    connected = False
    for s in services_to_try:
        for t in topics_to_try:
            try:
                print(f"Tentando conectar ao servico DDE '{s}' no topico '{t}'...")
                conversation.ConnectTo(s, t)
                print(f"[✓] CONECTADO com sucesso ao servico '{s}' e topico '{t}'!")
                connected = True
                break
            except Exception as e:
                # print(f"    Falhou: {e}")
                pass
        if connected:
            break

    if not connected:
        print("[!] Nao foi possivel conectar via DDE direta aos servicos testados.")
        return

    try:
        # Tenta requisitar a cotacao
        items = ["PETR4.Ult", "PETR4:Ult", "Ult", "PETR4"]
        for it in items:
            try:
                res = conversation.Request(it)
                print(f"[✓] Item '{it}' retornado: {res}")
            except Exception as e:
                print(f"[-] Item '{it}' erro: {e}")
    finally:
        print("Finalizando teste DDE.")


if __name__ == "__main__":
    test_tryd_dde()
