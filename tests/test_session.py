"""
Teste de histórico por sessão — simula exatamente os exemplos do README do avaliador.
"""
import httpx
import json

URL = "http://localhost:8000/messages"


def test_session():
    print(f"{'='*70}")
    print(f"{'TESTE DE HISTÓRICO POR SESSÃO (session_id)':^70}")
    print(f"{'='*70}")

    # ── Teste 1: Com session_id repetido (deve manter contexto) ──
    print(f"\n{'─'*70}")
    print(f"  TESTE 1: session_id repetido → deve lembrar da conversa")
    print(f"{'─'*70}")

    session = "229"

    msgs = [
        {"message": "O que é composição?", "session_id": session},
        {"message": "Pode resumir em uma frase?", "session_id": session},
    ]

    for i, payload in enumerate(msgs, 1):
        print(f"\n  📩 [{i}] Eu: {payload['message']}")
        print(f"  🔑 Sessão: {payload['session_id']}")
        r = httpx.post(URL, json=payload, timeout=60.0)
        data = r.json()
        print(f"  💬 IA: {data['answer']}")
        sources = [s.get("section", "").replace("## ", "") for s in data.get("sources", [])]
        print(f"  📂 Fontes: {sources if sources else '[]'}")

    # ── Teste 2: Sem session_id (chamadas independentes) ──
    print(f"\n{'─'*70}")
    print(f"  TESTE 2: sem session_id → cada chamada é independente")
    print(f"{'─'*70}")

    msgs2 = [
        {"message": "O que é composição?"},
        {"message": "Pode resumir o que falamos?"},
    ]

    for i, payload in enumerate(msgs2, 1):
        print(f"\n  📩 [{i}] Eu: {payload['message']}")
        print(f"  🔑 Sessão: nenhuma")
        r = httpx.post(URL, json=payload, timeout=60.0)
        data = r.json()
        print(f"  💬 IA: {data['answer']}")
        sources = [s.get("section", "").replace("## ", "") for s in data.get("sources", [])]
        print(f"  📂 Fontes: {sources if sources else '[]'}")

    # ── Teste 3: session_id novo (sessão nova, sem histórico anterior) ──
    print(f"\n{'─'*70}")
    print(f"  TESTE 3: session_id novo → não deve ter histórico do teste 1")
    print(f"{'─'*70}")

    payload = {"message": "Pode resumir o que falamos?", "session_id": "sessao-nova-456"}
    print(f"\n  📩 Eu: {payload['message']}")
    print(f"  🔑 Sessão: {payload['session_id']}")
    r = httpx.post(URL, json=payload, timeout=60.0)
    data = r.json()
    print(f"  💬 IA: {data['answer']}")
    sources = [s.get("section", "").replace("## ", "") for s in data.get("sources", [])]
    print(f"  📂 Fontes: {sources if sources else '[]'}")

    print(f"\n{'='*70}")
    print(f"{'FIM DO TESTE DE SESSÃO':^70}")
    print(f"{'='*70}")


if __name__ == "__main__":
    test_session()
