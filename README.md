# Document Manager AI

A learning project for building an AI document manager.

## Planned features

- Store and retrieve documents.
- Generate document summaries using an LLM.
- Answer questions using relevant document passages.
- Search and read documents through tools and MCP.

## Planned technology stack

- Python and FastAPI
- PostgreSQL
- React and TypeScript

## Run locally

Make sure PostgreSQL 17 is running on port 5433 and `backend/.env` is configured. Open two terminals at the repository root.

**Backend**

```sh
.venv/bin/python -m uvicorn app.main:app --app-dir backend --reload
```

**Frontend** (use Node 24)

```sh
cd frontend
npm run dev
```

If your Mac picks up an older Node version and you installed Node 24 with Homebrew, run `export PATH="/opt/homebrew/opt/node@24/bin:$PATH"` before `npm run dev`.

Open the [app](http://localhost:5173) or the [API docs](http://127.0.0.1:8000/docs).

## Try passage search

From the repo root, apply the chunk schema to your configured PostgreSQL database:

```sh
psql -h 127.0.0.1 -p 5433 -U doc_manager_app -d doc_manager -W \
  -v ON_ERROR_STOP=1 -f backend/chunk_schema.sql
```

With the backend running, save a document titled **Juniper Community Center Guide**.
Use 24 lines of `General notices are posted by the front desk.` and finish with
`The Juniper recording studio closes at 8:45 p.m. on Fridays.`

Replace `DOCUMENT_ID` with the ID shown next to the saved document, then run:

```sh
.venv/bin/python backend/store_document_chunks.py DOCUMENT_ID

curl -sS 'http://127.0.0.1:8000/ask?search_mode=chunks' \
  -H 'Content-Type: application/json' \
  -d '{"question":"What time does the Juniper recording studio close on Fridays?"}'
```

Expect two indexed chunks and an answer of **8:45 p.m.** with a quote from
the guide. The `chunks` mode searches documents indexed by the script.

## Run with Docker Compose

Start Docker Desktop or Docker Engine with Compose. On a fresh checkout, run this from the repo root:

```bash
cp backend/compose.env.example backend/.env.compose
```

Set `DOC_MANAGER_DB_PASSWORD`, `DOC_MANAGER_GEMINI_API_KEY`, and
`DOC_MANAGER_GEMINI_MODEL` in `backend/.env.compose`.

Start React, FastAPI, and PostgreSQL:

```bash
docker compose --env-file backend/.env.compose up -d --build --wait
```

Open the [app](http://127.0.0.1:5174) or the [API docs](http://127.0.0.1:8001/docs).

To stop the services:

```bash
docker compose --env-file backend/.env.compose stop
```

## Demo

Doc Manager AI lets users ask questions across saved documents and
verify the answers against the original text.

**Question:** What time does Riverside Library open on weekdays?

**Answer:** 11 a.m.

**Source:** Riverside Library Hours

> Riverside Library opens at 11 a.m. on weekdays.

## How document Q&A works

```mermaid
flowchart LR
    UI[React frontend] -->|Question| API[FastAPI backend]
    API -->|Search for relevant text| DB[PostgreSQL with pgvector]
    API -->|Question and retrieved text| AI[Gemini]
    API -->|Answer, source, and quote| UI
```

The backend uses vector search to find relevant document text, then
passes that text to Gemini with the question. The UI shows the answer
alongside the source and a supporting quote.

## Evaluation

All five checks in `backend/eval_rag.py` passed against the local app.
They cover workshop and library opening hours, a rephrased question
about Tuesday hours, an undocumented entry fee, and an off-topic question.

These checks cover five specific cases. Broader evaluation would need
more documents and questions.