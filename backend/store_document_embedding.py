from json import dumps
from pathlib import Path
from argparse import ArgumentParser

from dotenv import dotenv_values
from google import genai
from sqlalchemy import text

from app.db import engine
from embedding_demo import embed_text


def main(document_id: int) -> None:
    config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
    api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("Set DOC_MANAGER_GEMINI_API_KEY in backend/.env.")

    with engine.connect() as connection:
        document = (
            connection.execute(
                text("SELECT id, title, text FROM documents WHERE id = :id"),
                {"id": document_id},
            )
            .mappings()
            .one_or_none()
        )

    if document is None:
        raise SystemExit(f"Document {document_id} was not found.")

    content = f"title: {document['title']} | text: {document['text']}"
    with genai.Client(api_key=api_key) as client:
        values = embed_text(client, content)

    with engine.begin() as connection:
        saved = connection.execute(
            text("""
                INSERT INTO document_embeddings (document_id, model_name, embedding)
                VALUES (:document_id, :model_name, CAST(:embedding AS vector))
                ON CONFLICT (document_id) DO UPDATE
                SET model_name = EXCLUDED.model_name,
                    embedding = EXCLUDED.embedding
                RETURNING document_id, vector_dims(embedding) AS dimensions
            """),
            {
                "document_id": document["id"],
                "model_name": "gemini-embedding-2",
                "embedding": dumps(values),
            },
        ).one()

    print(f"Saved document {saved.document_id} with {saved.dimensions} dimensions.")


if __name__ == "__main__":
    parser = ArgumentParser(description="Store an embedding for one document.")
    parser.add_argument("document_id", type=int)
    main(parser.parse_args().document_id)
