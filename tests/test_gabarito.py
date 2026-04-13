"""
Teste manual do gabarito — mostra cada interação completa pra você avaliar.
"""
import httpx
import json

URL = "http://localhost:8000/messages"

# Perguntas do gabarito do avaliador (README.md)
GABARITO = [
    {
        "pergunta": "O que é composição?",
        "fonte_esperada": "Composição",
        "esperado": "definição breve e observação de uso prático"
    },
    {
        "pergunta": "Quando usar herança?",
        "fonte_esperada": "Herança",
        "esperado": "citar cenários de semelhança de contrato/comportamento"
    },
    {
        "pergunta": "Qual o papel da orquestração?",
        "fonte_esperada": "Orquestração",
        "esperado": "coordenar decisão de fluxo, tool e chamada do LLM"
    },
    {
        "pergunta": "Qual o papel da Tool de conhecimento?",
        "fonte_esperada": "Tool de conhecimento",
        "esperado": "recupera contexto da KB, não responde direto ao usuário"
    },
    {
        "pergunta": "A tool deve responder diretamente ao usuário?",
        "fonte_esperada": "Tool de conhecimento",
        "esperado": "explicar que a tool recupera contexto e o LLM gera resposta final"
    },
    {
        "pergunta": "Como agir sem contexto suficiente?",
        "fonte_esperada": "Fallback (sources: [])",
        "esperado": "fallback padrão com sources vazio"
    },
    {
        "pergunta": "Onde colocar regra de negócio, no endpoint ou no fluxo interno?",
        "fonte_esperada": "Endpoint de API / Responsabilidade única",
        "esperado": "regra de negócio fora do endpoint, separar orquestração"
    },
]


def run():
    print(f"{'='*70}")
    print(f"{'TESTE MANUAL DO GABARITO — AVALIAÇÃO PESSOAL':^70}")
    print(f"{'='*70}")
    print(f"Cada interação mostra: pergunta, resposta completa da IA, fontes e o que o avaliador espera.\n")

    for i, item in enumerate(GABARITO, 1):
        pergunta = item["pergunta"]
        
        print(f"{'─'*70}")
        print(f"  #{i} PERGUNTA: {pergunta}")
        print(f"  📌 FONTE ESPERADA: {item['fonte_esperada']}")
        print(f"  📋 O QUE O AVALIADOR ESPERA: {item['esperado']}")
        print(f"{'─'*70}")
        
        try:
            r = httpx.post(URL, json={"message": pergunta}, timeout=60.0)
            data = r.json()
            
            answer = data.get("answer", "")
            sources = data.get("sources", [])
            source_names = [s.get("section", "").replace("## ", "") for s in sources]
            
            print(f"\n  💬 RESPOSTA DA IA:")
            print(f"  {answer}")
            print(f"\n  📂 FONTES RETORNADAS: {source_names if source_names else '[] (fallback)'}")
            print()
            
        except Exception as e:
            print(f"\n  🔥 ERRO: {e}\n")

    print(f"{'='*70}")
    print(f"{'FIM DO GABARITO':^70}")
    print(f"{'='*70}")


if __name__ == "__main__":
    run()
