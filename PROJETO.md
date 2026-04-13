# Python Agent Challenge — Entrega do Deivid

## Sobre o projeto

Esse é meu backend pro desafio de agente com IA. A ideia é simples: o usuário manda uma pergunta, o sistema busca na base de conhecimento técnica e a IA responde com base no que encontrou. Se não encontrou nada relevante, devolve uma mensagem padrão dizendo que não sabe.

Usei **FastAPI** porque o Swagger automático facilita demais pra testar, e tudo roda por variável de ambiente — nada hardcoded.

## Como rodar

### Pré-requisitos
- Docker instalado **ou** Python 3.11+ com pip

### Com Docker (recomendado)

```bash
cp .env.example .env
# edite o .env com sua chave de API
docker compose up -d --build
```

### Sem Docker (local)

```bash
cp .env.example .env
# edite o .env com sua chave de API
pip install -r requirements.txt
python -m app.main
```

A API fica disponível em `http://localhost:8000`.  
Swagger automático em `http://localhost:8000/docs`.

## Variáveis de ambiente

| Variável | Descrição | Exemplo |
|----------|-----------|---------|
| `KB_URL` | URL da base de conhecimento (Markdown) | URL do desafio |
| `LLM_PROVIDER` | Provedor da IA (`openai` ou `gemini`) | `gemini` |
| `LLM_MODEL` | Modelo a ser usado | `gemini-1.5-flash` |
| `LLM_API_KEY` | Chave de API do provedor | sua chave |
| `LLM_BASE_URL` | URL base (OpenAI) | `https://api.openai.com/v1` |
| `HOST` | Host do servidor | `0.0.0.0` |
| `PORT` | Porta do servidor | `8000` |

## Como funciona o fluxo

O fluxo segue o que o desafio pede: **tool busca contexto → LLM gera resposta → API devolve JSON**.

1. A rota `POST /messages` recebe a mensagem do usuário.
2. O **orquestrador** chama a **tool de conhecimento** que faz um GET na `KB_URL` via HTTP.
3. A tool separa o Markdown em seções e calcula qual é a mais relevante pra pergunta (por score de palavras).
4. O orquestrador monta o prompt com o contexto que a tool trouxe e manda pro **LLM** (OpenAI ou Gemini, depende do `.env`).
5. O LLM gera a resposta e o sistema devolve `answer` + `sources`.
6. Se a tool não encontrou nenhuma seção relevante, o sistema retorna o fallback: `"Não encontrei informação suficiente na base para responder essa pergunta."` com `sources: []`.

## Regras que passei pro agente

- Responder **só** com base no contexto que a tool trouxe da KB.
- Não inventar informação que não esteja no contexto.
- Se o contexto não cobre a pergunta, devolver o fallback exato.
- Se o usuário mandar `session_id` e fizer referência ao histórico (tipo "resuma o que falamos"), usar o histórico pra responder.

## Memória por sessão

Se o `session_id` for enviado na requisição, o sistema mantém um histórico curto daquela conversa (últimas 5 trocas). Isso permite que o usuário faça perguntas de acompanhamento tipo "pode resumir?" ou "e sobre herança?".

- Cada `session_id` é isolado — uma sessão não vaza pra outra.
- Se não mandar `session_id`, cada chamada é independente.
- A memória fica em memória RAM do processo (não persiste entre reinícios).

## Estrutura do projeto

```
app/
├── main.py                    # Ponto de entrada, configura FastAPI
├── routes/
│   └── messages.py            # Rota POST /messages e schemas
├── services/
│   ├── llm_base.py            # Classe abstrata pros provedores de LLM
│   ├── openai_service.py      # Integração com OpenAI
│   ├── gemini_service.py      # Integração com Google Gemini
│   ├── knowledge_service.py   # Tool que busca a KB via HTTP
│   └── orchestrator.py        # Orquestrador do fluxo completo
tests/
├── check_prompts.py           # Bateria de testes automática
├── test_gabarito.py           # Teste manual com o gabarito do avaliador
└── test_session.py            # Teste de memória por sessão
```

## Testando

### Pergunta técnica

```bash
curl -X POST "http://localhost:8000/messages" \
  -H "Content-Type: application/json" \
  -d '{"message":"O que é composição?"}'
```

### Pergunta fora do escopo

```bash
curl -X POST "http://localhost:8000/messages" \
  -H "Content-Type: application/json" \
  -d '{"message":"Como fazer um bolo?"}'
```

### Com sessão

```bash
curl -X POST "http://localhost:8000/messages" \
  -H "Content-Type: application/json" \
  -d '{"message":"O que é composição?","session_id":"sessao-123"}'

curl -X POST "http://localhost:8000/messages" \
  -H "Content-Type: application/json" \
  -d '{"message":"Pode resumir em uma frase?","session_id":"sessao-123"}'
```

## Makefile

```bash
make up      # sobe o ambiente com docker
make down    # derruba
make test    # roda os testes
```

## Decisões técnicas

- **FastAPI** pela praticidade e Swagger automático.
- **httpx** pra buscar a KB via HTTP (assíncrono, leve).
- **Score por palavras** na tool em vez de busca vetorial — a KB é pequena, não precisa de complexidade extra.
- **Provedor configurável** — basta mudar `LLM_PROVIDER` e `LLM_MODEL` no `.env` pra trocar entre OpenAI e Gemini sem mexer no código.
- **Sem banco de dados** — a memória de sessão fica em RAM, suficiente pro escopo do desafio.
