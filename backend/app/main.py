from fastapi import FastAPI

from .schemas import DocumentCreate

app = FastAPI(title="Document Manager AI")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/documents")
def receive_document(document: DocumentCreate) -> DocumentCreate:
    return document
