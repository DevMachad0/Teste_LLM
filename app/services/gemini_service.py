# Serviço do Google Gemini — mesma lógica da OpenAI, mas usando o SDK do Google.
# Modelo e chave vêm do .env também.

import os
import google.generativeai as genai
from app.services.llm_base import LLMService
from typing import List, Dict, Optional

class GeminiService(LLMService):
    def __init__(self, model: str = None, api_key: str = None):
        # Configura o SDK do Gemini com as credenciais do ambiente
        self.model_name = model or os.getenv("LLM_MODEL")
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        genai.configure(api_key=self.api_key)
        self.model = genai.GenerativeModel(self.model_name)

    async def generate(self, prompt: str, context: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        # O Gemini não tem o conceito de "system message" como a OpenAI,
        # então junto tudo num prompt só: instrução + histórico + pergunta
        parts = [context]

        if history:
            for msg in history:
                role = "Usuário" if msg["role"] == "user" else "Assistente"
                parts.append(f"{role}: {msg['content']}")

        parts.append(f"Pergunta do usuário: {prompt}")

        full_prompt = "\n\n".join(parts)
        response = self.model.generate_content(full_prompt)
        return response.text
