# Tool de conhecimento — busca a base Markdown via HTTP e retorna o trecho certo.
# Esse serviço é a "tool" do agente. Ele faz o download da KB pela URL
# configurada no .env (KB_URL), separa por seções e devolve a mais relevante.
# A busca não é por IA, é por score de palavras — simples e funcional.

import httpx
import re
import os
from typing import List, Dict, Optional

class KnowledgeService:
    def __init__(self):
        # URL da base de conhecimento — vem do .env
        self.kb_url = os.getenv("KB_URL")
        # Cache pra não ficar baixando toda hora
        self._cache = None

    async def _fetch_kb(self) -> str:
        # Faz o GET na URL da KB — obrigatório ser via HTTP pelo desafio
        async with httpx.AsyncClient() as client:
            response = await client.get(self.kb_url)
            response.raise_for_status()
            return response.text

    def _parse_sections(self, content: str) -> List[Dict[str, str]]:
        # Pega o Markdown inteiro e quebra nos separadores '---'
        # Cada bloco que começa com '## Titulo' vira uma seção
        blocks = content.split("---")
        sections = []

        for block in blocks:
            block = block.strip()
            if not block:
                continue

            header_match = re.search(r"^##\s+(.*)$", block, re.MULTILINE)
            if header_match:
                section_name = header_match.group(1).strip()
                sections.append({
                    "name": f"## {section_name}",
                    "content": block
                })

        return sections

    async def get_all_sections(self) -> List[Dict[str, str]]:
        # Retorna todas as seções (usa cache pra não baixar de novo)
        if not self._cache:
            content = await self._fetch_kb()
            self._cache = self._parse_sections(content)
        return self._cache

    async def get_relevant_context(self, query: str) -> List[Dict[str, str]]:
        # Recebe a pergunta do usuário e calcula um score pra cada seção
        # Quanto mais palavras da pergunta batem com o título/conteúdo, maior o score
        if not self._cache:
            content = await self._fetch_kb()
            self._cache = self._parse_sections(content)

        query_lower = query.lower()
        query_words = set(re.findall(r'\w{3,}', query_lower))

        scored = []
        for section in self._cache:
            score = 0
            section_name = section["name"].replace("## ", "").lower()
            section_content = section["content"].lower()

            # Se o nome da seção aparece direto na pergunta, peso alto (10 pontos)
            if section_name in query_lower:
                score += 10

            # Se alguma palavra da pergunta bate com o título, peso médio (5 pontos cada)
            for word in query_words:
                if word in section_name:
                    score += 5

            # Se alguma palavra da pergunta aparece no conteúdo, peso baixo (1 ponto cada)
            for word in query_words:
                if word in section_content:
                    score += 1

            if score > 0:
                scored.append((section, score))

        scored.sort(key=lambda x: x[1], reverse=True)

        # Retorna só a seção com mais score (se tiver pelo menos 2 pontos)
        if scored and scored[0][1] >= 2:
            return [scored[0][0]]
        return []

# Instância global — usada pelo orquestrador
knowledge_service = KnowledgeService()
