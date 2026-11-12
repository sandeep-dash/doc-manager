from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from .db import engine
from .schemas import DocumentAnswer, DocumentCreate, DocumentQuestion, DocumentRead
from .gemini import GeminiError, answer_question, summarize_text
from .search import find_matching_document

app = FastAPI(title="Document Manager AI")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents", status_code=201)
def create_document(document: DocumentCreate) -> DocumentRead:
    with engine.begin() as connection:
        result = connection.execute(
            text("""
                INSERT INTO documents (title, text)
                VALUES (:title, :text)
                RETURNING id, title, text
                """),
            document.model_dump(),
        )
        return DocumentRead.model_validate(result.mappings().one())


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
    except GeminiSummaryError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return {"document_id": document.id, "summary": summary}


@app.post("/documents/{document_id}/ask")
def ask_document(document_id: int, request: DocumentQuestion) -> DocumentAnswer:
    document = get_document(document_id)

    try:
        answer = answer_question(document.text, request.question)
    except GeminiError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return DocumentAnswer(document_id=document.id, answer=answer)


@app.post("/ask")
def ask_documents(request: DocumentQuestion) -> DocumentAnswer:
    document = find_matching_document(request.question)

    if document is None:
        raise HTTPException(status_code=404, detail="No matching document found")

    try:
        answer = answer_question(document.text, request.question)
    except GeminiError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error

    return DocumentAnswer(document_id=document.id, answer=answer)
