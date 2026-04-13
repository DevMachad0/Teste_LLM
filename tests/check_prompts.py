import httpx
import json
import time

def test_complete_suite():
    url = "http://localhost:8000/messages"
    
    # ── GABARITO DO AVALIADOR (direto do README.md) ──
    test_cases = [
        # Casos obrigatórios do avaliador
        ("O que é composição?", "Composição"),
        ("Qual o papel da Tool de conhecimento?", "Tool de conhecimento"),
        ("A tool deve responder diretamente ao usuário?", "Tool de conhecimento"),
        ("Como agir sem contexto suficiente?", None),  # Fallback obrigatório
        
        # Gabarito expandido do avaliador
        ("Quando usar herança?", "Herança"),
        ("Qual o papel da orquestração?", "Orquestração"),
        ("Onde colocar regra de negócio, no endpoint ou no fluxo interno?", "Endpoint de API"),
        
        # Sessões extras pra garantir cobertura
        ("O que é responsabilidade única?", "Responsabilidade única"),
        ("Por que a validação é importante?", "Validação"),
        ("Como usar instruções de sistema?", "Instruções de sistema"),
        ("Como funciona a rastreabilidade?", "Rastreabilidade"),
        ("Qual o papel do LLM no fluxo?", "LLM no fluxo principal"),
        ("O que é resposta estruturada?", "Resposta estruturada"),
        ("O que fazer na falta de contexto?", "Falta de contexto"),
        ("Quais as boas práticas gerais?", "Boas práticas gerais"),
        ("Quais os limites desta base?", "Limites desta base"),
        
        # Fallback
        ("Como fazer um risoto?", None),
    ]

    print(f"{'='*60}")
    print(f"{'GABARITO DO AVALIADOR + COBERTURA COMPLETA':^60}")
    print(f"{'='*60}\n")

    results = []
    
    for question, expected_section in test_cases:
        print(f"Testando: '{question}'...")
        payload = {"message": question, "session_id": "229"}
        
        try:
            start_time = time.time()
            response = httpx.post(url, json=payload, timeout=60.0)
            elapsed = time.time() - start_time
            
            data = response.json()
            answer = data.get("answer", "")
            sources = [s.get("section", "").replace("## ", "") for s in data.get("sources", [])]
            
            success = False
            if expected_section is None:
                # Fallback: sem sources e com a mensagem padrão
                fallback_msg = "Não encontrei informação suficiente na base para responder essa pergunta."
                success = len(sources) == 0 and fallback_msg in answer
            else:
                success = any(expected_section.lower() in s.lower() for s in sources)

            status_icon = "✅" if success else "❌"
            results.append((question, expected_section, status_icon, elapsed))
            
            print(f"  {status_icon} ({elapsed:.1f}s) sources={sources}")
            if not success:
                print(f"    ⚠ Esperava: '{expected_section}' | Recebeu: {sources}")
                print(f"    Resposta: {answer[:100]}...")
                
        except Exception as e:
            print(f"  🔥 Erro: {e}")
            results.append((question, expected_section, "🔥", 0))

    # ── Resumo ──
    print(f"\n{'='*60}")
    print(f"{'RESUMO':^60}")
    print(f"{'='*60}")
    print(f"{'PERGUNTA':<40} | {'SESSÃO':<20} | {'ST'}")
    print("-" * 65)
    for q, s, icon, _ in results:
        q_short = (q[:37] + '..') if len(q) > 37 else q
        s_name = s if s else "Fallback"
        print(f"{q_short:<40} | {s_name:<20} | {icon}")
    
    total = len(results)
    passed = sum(1 for _, _, icon, _ in results if icon == "✅")
    print(f"\n📊 {passed}/{total} testes passaram.")
    print(f"{'='*60}")

    # ── TESTE DE MEMÓRIA (session_id) ──
    print(f"\n{'='*60}")
    print(f"{'TESTE DE MEMÓRIA POR SESSÃO':^60}")
    print(f"{'='*60}")
    
    mem_session = "MEMORY_TEST_229"
    
    conversation = [
        ("O que é composição?", True),
        ("Pode resumir em uma frase?", True),
        ("E herança?", True),
        ("Qual a diferença entre as duas coisas que falamos?", True),
    ]
    
    print(f"Sessão: {mem_session}\n")
    
    last_answer = ""
    for msg, _ in conversation:
        print(f"  Eu: {msg}")
        try:
            r = httpx.post(url, json={"message": msg, "session_id": mem_session}, timeout=60.0)
            data = r.json()
            last_answer = data.get("answer", "")
            sources = [s.get("section", "").replace("## ", "") for s in data.get("sources", [])]
            short = (last_answer[:120] + '...') if len(last_answer) > 120 else last_answer
            print(f"  IA: {short}")
            if sources:
                print(f"  📂 Fontes: {sources}")
            print()
        except Exception as e:
            print(f"  🔥 Erro: {e}\n")

    print(f"{'='*60}")


if __name__ == "__main__":
    print("Rodando bateria de testes conforme gabarito do avaliador...\n")
    test_complete_suite()
