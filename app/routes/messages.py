# Rota principal da API — POST /messages
# Aqui eu defino os schemas de entrada/saída e a rota que o avaliador vai bater.
# Mantive simples: recebe a mensagem, passa pro orquestrador, devolve o JSON.

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import List, Optional
from app.services.orchestrator import orchestrator

# Schema de entrada — o que o usuário manda
class MessageRequest(BaseModel):
    message: str = Field(..., description="Pergunta do usuário")
    session_id: Optional[str] = Field(None, description="ID da sessão pra manter histórico")

# Schema de saída — o que a API devolve
class SourceItem(BaseModel):
    section: str

class MessageResponse(BaseModel):
    answer: str
    sources: List[SourceItem]

router = APIRouter()

@router.post("/messages", response_model=MessageResponse)
async def post_message(request: MessageRequest):
    # Endpoint obrigatório do desafio.
    # Recebe a message, chama o orquestrador que cuida de tudo (tool + LLM),
    # e devolve answer + sources no formato do contrato.
    try:
        return await orchestrator.process_message(
            message=request.message,
            session_id=request.session_id
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
