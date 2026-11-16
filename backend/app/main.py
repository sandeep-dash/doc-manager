from json import dumps
from typing import Literal

from fastapi import FastAPI, HTTPException, Query
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from .db import engine
from .embeddings import EMBEDDING_MODEL, embed_document
from .gemini import GeminiError, answer_question, summarize_text
from .schemas import (
    DocumentAnswer,
    DocumentCreate,
    DocumentListItem,
    DocumentQuestion,
    DocumentRead,
)
from .search import (
    find_matching_document,
    find_semantic_chunk,
    find_semantic_document,
)

app = FastAPI(title="Document Manager AI")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents", status_code=201)
def create_document(document: DocumentCreate) -> DocumentRead:
    try:
        embedding = embed_document(document.title, document.text)
    except GeminiError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    with engine.begin() as connection:
        row = (
            connection.execute(
                text("""
                INSERT INTO documents (title, text)
                VALUES (:title, :text)
                RETURNING id, title, text
            """),
                document.model_dump(),
            )
            .mappings()
            .one()
        )

        connection.execute(
            text("""
                INSERT INTO document_embeddings (document_id, model_name, embedding)
                VALUES (:document_id, :model_name, CAST(:embedding AS vector))
            """),
            {
                "document_id": row["id"],
                "model_name": EMBEDDING_MODEL,
                "embedding": dumps(embedding),
            },
        )

        saved_document = DocumentRead.model_validate(row)

    return saved_document


@app.get("/health/db")
def database_health() -> dict[str, str]:
    try:
        with engine.connect() as connection:
            database, user = connection.execute(
                text("SELECT current_database(), current_user")
            ).one()
    except OperationalError as error:
        raise HTTPException(
            status_code=503,
            detail="Database connection unavailable",
        ) from error

    return {"status": "ok", "database": database, "user": user}


@app.get("/documents/{document_id}")
def get_document(document_id: int) -> DocumentRead:
    with engine.connect() as connection:
        row = (
            connection.execute(
                text("""
                SELECT id, title, text
                FROM documents
                WHERE id = :document_id
                """),
                {"document_id": document_id},
            )
            .mappings()
            .one_or_none()
        )

    if row is None:
        raise HTTPException(status_code=404, detail="Document not found")

    return DocumentRead.model_validate(row)


@app.post("/documents/{document_id}/summary")
def create_document_summary(document_id: int) -> dict[str, int | str]:
    document = get_document(document_id)

    try:
        summary = summarize_text(document.text)
    except GeminiError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return {"document_id": document.id, "summary": summary}


@app.post("/documents/{document_id}/ask")
def ask_document(document_id: int, request: DocumentQuestion) -> DocumentAnswer:
    document = get_document(document_id)

    try:
        answer, quote = answer_question(document.text, request.question)
    except GeminiError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return DocumentAnswer(
        document_id=document.id,
        document_title=document.title,
        answer=answer,
        source_quote=quote,
    )


@app.post("/ask")
def ask_documents(
    request: DocumentQuestion,
    search_mode: Literal["keyword", "semantic", "chunks"] = "keyword",
) -> DocumentAnswer:
    try:
        if search_mode == "chunks":
            document = find_semantic_chunk(request.question)
        elif search_mode == "semantic":
            document = find_semantic_document(request.question)
        else:
            document = find_matching_document(request.question)

        if document is None:
            raise HTTPException(status_code=404, detail="No matching document found")

        answer, quote = answer_question(document.text, request.question)
    except GeminiError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return DocumentAnswer(
        document_id=document.id,
        document_title=document.title,
        answer=answer,
        source_quote=quote,
    )


@app.get("/documents")
def list_documents(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
) -> list[DocumentListItem]:
    with engine.connect() as connection:
        rows = (
            connection.execute(
                text("""
                SELECT id, title
                FROM documents
                ORDER BY id DESC
                LIMIT :limit OFFSET :offset
            """),
                {"limit": limit, "offset": offset},
            )
            .mappings()
            .all()
        )

    return [DocumentListItem.model_validate(row) for row in rows]
