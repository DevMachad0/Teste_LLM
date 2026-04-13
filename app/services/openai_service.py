# Serviço da OpenAI — faz a chamada pro ChatGPT.
# Pega modelo, chave e URL tudo do .env pra manter flexível.
# O context que chega aqui é o prompt de sistema montado pelo orquestrador.

import os
from openai import AsyncOpenAI
from app.services.llm_base import LLMService
from typing import List, Dict, Optional

class OpenAIService(LLMService):
    def __init__(self, model: str = None, api_key: str = None, base_url: str = None):
        # Tudo vem do ambiente — modelo, chave e URL base
        self.model = model or os.getenv("LLM_MODEL")
        self.api_key = api_key or os.getenv("LLM_API_KEY")
        self.base_url = base_url or os.getenv("LLM_BASE_URL")
        self.client = AsyncOpenAI(api_key=self.api_key, base_url=self.base_url)

    async def generate(self, prompt: str, context: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        # Monta a lista de mensagens pro chat da OpenAI
        # context vira o system message, histórico vai no meio, pergunta no final
        messages = [
            {"role": "system", "content": context}
        ]

        # Se tiver histórico da sessão, coloca entre o system e a pergunta
        if history:
            messages.extend(history)

        # Pergunta atual do usuário
        messages.append({"role": "user", "content": prompt})

        response = await self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            temperature=0.0
        )

        return response.choices[0].message.content
