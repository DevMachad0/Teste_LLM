import asyncio
import os
from unittest.mock import AsyncMock, MagicMock
from app.services.knowledge_service import knowledge_service
from app.routes.messages import MessageResponse

# Mock do LLM para simular as duas chamadas
class MockLLM:
    async def generate(self, prompt, context, history=None):
        if "lista de sessões" in context.lower():
            # Simula a primeira chamada de intenção
            if "composição" in prompt.lower():
                return "[CONSULTAR: ## Composição]"
            return "FALLBACK"
        else:
            # Simula a segunda chamada de resposta final
            return f"Resposta baseada no contexto: {context[:50]}..."

async def test_orchestration():
    from app.services.orchestrator import Orchestrator
    orchestrator = Orchestrator()
    
    # Mockando a escolha do serviço de LLM
    orchestrator._get_llm_service = MagicMock(return_value=MockLLM())
    
    print("--- Teste 1: Pergunta sobre Composição ---")
    res = await orchestrator.process_message("O que é composição?")
    print(f"Resultado: {res}")
    assert "## Composição" in str(res.get("sources"))
    
    print("\n--- Teste 2: Pergunta fora da base ---")
    res = await orchestrator.process_message("Qual a cor do cavalo branco?")
    print(f"Resultado: {res}")
    assert "Não encontrei informação" in res.get("answer")

if __name__ == "__main__":
    os.environ["KB_URL"] = "https://raw.githubusercontent.com/igortce/python-agent-challenge/refs/heads/main/python_agent_knowledge_base.md"
    asyncio.run(test_orchestration())
