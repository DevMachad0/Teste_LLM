# Orquestrador — o cérebro do agente.
# Ele coordena o fluxo: recebe a pergunta, chama a tool pra buscar contexto,
# monta o prompt e manda pro LLM gerar a resposta.
# Se não achar contexto, devolve o fallback padrão.
# Se tiver session_id, mantém um histórico curto das últimas 5 interações.

import os
import re
from typing import Dict, Optional
from app.services.knowledge_service import knowledge_service
from app.services.openai_service import OpenAIService
from app.services.gemini_service import GeminiService

# Instruções pro LLM — mantive curto e direto.
# Basicamente: responda só com base no contexto, sem inventar.
# Se não tiver contexto, manda o fallback padrão.
AGENT_PROMPT = """Você é um assistente técnico de backend Python.
Responda com base APENAS no contexto fornecido pela tool de conhecimento.
Seja direto. Não invente informação fora do contexto.

Se o contexto abaixo não cobrir a pergunta, responda exatamente:
"Não encontrei informação suficiente na base para responder essa pergunta."

Se o usuário fizer referência a algo do histórico (como "resuma o que falamos"), use o histórico para responder.

CONTEXTO (recuperado pela tool):
{context}

HISTÓRICO:
{history}
"""


class Orchestrator:
    def __init__(self):
        # Dicionário pra guardar o histórico de cada sessão separadamente
        self.memory = {}

    def _get_llm_service(self):
        # Decide qual provedor usar baseado na variável LLM_PROVIDER do .env
        # Se for gemini usa GeminiService, senão usa OpenAI como padrão
        provider = os.getenv("LLM_PROVIDER", "openai").lower()
        if provider == "gemini":
            return GeminiService()
        return OpenAIService()

    def _get_history(self, session_id: Optional[str]) -> str:
        # Recupera o histórico da sessão formatado como texto
        # Se não tem sessão ou não tem histórico, retorna vazio
        if not session_id or session_id not in self.memory:
            return "(vazio)"
        lines = []
        for msg in self.memory[session_id]:
            role = "Usuário" if msg["role"] == "user" else "Assistente"
            lines.append(f"{role}: {msg['content']}")
        return "\n".join(lines)

    def _save_to_memory(self, session_id: Optional[str], user_msg: str, ai_msg: str):
        # Salva a interação no histórico daquela sessão
        # Mantém no máximo 5 trocas (10 mensagens) pra não estourar memória
        if not session_id:
            return
        if session_id not in self.memory:
            self.memory[session_id] = []
        self.memory[session_id].append({"role": "user", "content": user_msg})
        self.memory[session_id].append({"role": "assistant", "content": ai_msg})
        self.memory[session_id] = self.memory[session_id][-10:]

    async def process_message(self, message: str, session_id: Optional[str] = None) -> Dict:
        # Fluxo principal do agente. Cada passo tá separado e logado no terminal.

        # Passo 1 — Valida se a mensagem não tá vazia
        if not message or not message.strip():
            return {
                "answer": "Não encontrei informação suficiente na base para responder essa pergunta.",
                "sources": []
            }

        print(f"\n{'─'*50}")
        print(f"📩 Mensagem: \"{message}\"")
        print(f"🔑 Sessão: {session_id or 'nenhuma'}")

        # Passo 2 — Chama a tool de conhecimento pra buscar contexto na KB via HTTP
        print(f"🔧 [TOOL] Consultando KB via HTTP...")
        relevant = await knowledge_service.get_relevant_context(message)

        sections_used = []
        context_text = ""

        if relevant:
            for s in relevant:
                name = s["name"].replace("## ", "")
                sections_used.append(name)
            context_text = "\n\n---\n\n".join([s["content"] for s in relevant])
            print(f"📂 [TOOL] Sessão encontrada: {sections_used}")
        else:
            print(f"⚠️  [TOOL] Nenhuma sessão relevante.")

        # Passo 3 — Pega o histórico da sessão (se tiver)
        history_text = self._get_history(session_id)
        print(f"📜 Histórico: {history_text[:80]}{'...' if len(history_text) > 80 else ''}")

        # Passo 4 — Monta o prompt e manda pro LLM
        print(f"🤖 [LLM] Gerando resposta...")
        llm = self._get_llm_service()

        prompt = AGENT_PROMPT.format(
            context=context_text if context_text else "(nenhum contexto encontrado)",
            history=history_text
        )

        answer = await llm.generate(message, prompt)
        answer = answer.strip()

        # Passo 5 — Checa se a resposta é fallback
        fallback_msg = "Não encontrei informação suficiente na base para responder essa pergunta."
        if fallback_msg in answer:
            answer = fallback_msg
            sections_used = []
            print(f"⚠️  [LLM] Fallback ativado.")
        else:
            print(f"✅ [LLM] Resposta gerada: {sections_used}")

        print(f"💬 Resposta: {answer[:120]}{'...' if len(answer) > 120 else ''}")
        print(f"{'─'*50}")

        # Passo 6 — Salva no histórico da sessão
        self._save_to_memory(session_id, message, answer)

        sources = [{"section": s} for s in sections_used]
        return {"answer": answer, "sources": sources}

# Instância global — usada pela rota /messages
orchestrator = Orchestrator()
