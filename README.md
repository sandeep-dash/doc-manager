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