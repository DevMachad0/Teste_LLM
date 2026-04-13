# Classe base pra qualquer provedor de LLM.
# Tanto o OpenAIService quanto o GeminiService herdam daqui.
# A ideia é ter um contrato único: se amanha quiser trocar de IA,
# é só criar outra classe que implemente o generate().

from abc import ABC, abstractmethod
from typing import List, Dict, Optional

class LLMService(ABC):
    @abstractmethod
    async def generate(self, prompt: str, context: str, history: Optional[List[Dict[str, str]]] = None) -> str:
        # Recebe a pergunta (prompt), as instruções do sistema (context)
        # e opcionalmente o histórico. Retorna a resposta em texto.
        pass
