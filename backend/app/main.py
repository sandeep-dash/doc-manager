from fastapi import FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from .db import engine
from .schemas import DocumentCreate, DocumentRead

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
