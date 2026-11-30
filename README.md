# Cookie May: RAG Chatbot for a Clothing Store

A chatbot on a clothing store website (practice project) that answers from the store notes.
Its answers can be scored automatically by [agent-eval](https://github.com/7z1x/agent-eval).

## Features
- **RAG**: store notes are chunked, embedded (`gemini-embedding-2`) and stored in PostgreSQL + pgvector. The top 3 chunks are sent to Gemini.
- **Redis cache**: identical first questions are answered from cache (5 minutes).
- **Redis session**: the last 6 messages are remembered (expires 30 minutes after the last message).
- **WebSocket** `/ws` for chat, plus `POST /chat`.
- **Webhook** `POST /webhook/evaluations`: receives evaluation results, protected by a shared secret.
- **Automated tests** and lint on GitHub Actions.

## Flow

```
browser -- WebSocket --> FastAPI --> Redis (session, cache)
                            |
                            +--> pgvector (top 3 chunks) --> Gemini
agent-eval -- webhook --> FastAPI --> Redis (latest report)
```

## Structure
| Path | Content |
|---|---|
| `app/main.py` | endpoints |
| `app/chat.py` | chat history |
| `app/rag.py` | retrieval, prompt, cache |
| `app/clients.py` | Gemini, pgvector, Redis connections |
| `app/config.py` | settings |
| `app/schemas.py` | input models |
| `scripts/` | indexing, retrieval evaluation |
| `data/` | store notes |
| `web/` | store page and chat |
| `tests/` | automated tests |

## Getting started
Requires Python 3.13, PostgreSQL with pgvector (for example Supabase), Redis and a Gemini API key.

```
py -3.13 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
```

Fill in `.env`, then:

```
.venv\Scripts\python -m scripts.index_data
.venv\Scripts\python -m uvicorn app.main:app
```

Open http://127.0.0.1:8000. Run `index_data` again whenever `data/knowledge.txt` changes.

## Tests
No `.env` or external services needed.

```
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m ruff check .
.venv\Scripts\python -m pytest
```

## Retrieval evaluation
`python -m scripts.evaluate_retrieval` runs 10 questions and reports top-1 and top-3 hits.

## Limitations
- Only run locally so far.
- Very small dataset.
- Only the latest evaluation report is stored (1 day); there is no page to view it.
- No rate limiting or queue yet.
