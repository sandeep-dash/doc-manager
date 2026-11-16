from argparse import ArgumentParser
from json import dumps

from sqlalchemy import text

from app.chunking import split_text
from app.db import engine
from app.embeddings import EMBEDDING_MODEL, embed_document


def main() -> None:
    parser = ArgumentParser(description="Index chunks for one saved document.")
    parser.add_argument("document_id", type=int)
    document_id = parser.parse_args().document_id
    params = {"document_id": document_id}

    with engine.connect() as connection:
        document = (
            connection.execute(
                text("SELECT title, text FROM documents WHERE id = :document_id"),
                params,
            )
            .mappings()
            .one_or_none()
        )

    if document is None:
        raise SystemExit(f"Document {document_id} was not found.")

    chunks = split_text(document["text"])
    if not chunks:
        raise SystemExit(f"Document {document_id} has no text to index.")

    rows = [
        {
            "document_id": document_id,
            "chunk_index": index,
            "chunk_text": chunk,
            "model_name": EMBEDDING_MODEL,
            "embedding": dumps(embed_document(document["title"], chunk)),
        }
        for index, chunk in enumerate(chunks)
    ]

    with engine.begin() as connection:
        connection.execute(
            text("DELETE FROM document_chunks WHERE document_id = :document_id"),
            params,
        )
        connection.execute(
            text("""
                INSERT INTO document_chunks
                    (document_id, chunk_index, chunk_text, model_name, embedding)
                VALUES
                    (:document_id, :chunk_index, :chunk_text, :model_name,
                     CAST(:embedding AS vector))
            """),
            rows,
        )

    print(f"Indexed {len(rows)} chunk(s) for document {document_id}.")


if __name__ == "__main__":
    main()
