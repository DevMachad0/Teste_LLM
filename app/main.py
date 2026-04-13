# Ponto de entrada da aplicação.
# Aqui eu configuro o FastAPI, registro as rotas e inicio o servidor.
# O load_dotenv garante que o .env funcione tanto local quanto no Docker.

import os
from fastapi import FastAPI
from dotenv import load_dotenv

# Carrego as variáveis do .env antes de importar qualquer coisa que dependa delas
load_dotenv()

from app.routes.messages import router as messages_router

app = FastAPI(
    title="Python Agent Challenge API",
    description="API com orquestração de agente IA e base de conhecimento técnica",
    version="1.0.0"
)

# Registro a rota /messages que é a única obrigatória do desafio
app.include_router(messages_router)

@app.get("/")
async def root():
    # Rota de saúde — só pra ver se a API tá de pé e qual provedor tá configurado
    return {
        "status": "online",
        "docs": "/docs",
        "provider": os.getenv("LLM_PROVIDER"),
        "model": os.getenv("LLM_MODEL")
    }

if __name__ == "__main__":
    # Quando rodo direto com 'python -m app.main', ele sobe o uvicorn
    # HOST e PORT vêm do .env pra manter tudo configurável
    import uvicorn
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", 8000))
    uvicorn.run("app.main:app", host=host, port=port, reload=True)
