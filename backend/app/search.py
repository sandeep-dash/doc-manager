from sqlalchemy import text

from .db import engine
from .schemas import DocumentRead
from json import dumps

from .embeddings import EMBEDDING_MODEL, embed_question

FIND_DOCUMENT = text("""
    WITH question_terms AS (
        SELECT lexeme
        FROM unnest(to_tsvector('english', CAST(:question AS text)))
    )
    SELECT d.id, d.title, d.text
    FROM documents AS d
    JOIN question_terms AS q
      ON q.lexeme = ANY (
          tsvector_to_array(to_tsvector('english', d.title || ' ' || d.text))
      )
    GROUP BY d.id
    ORDER BY count(*) DESC, d.id ASC
    LIMIT 1
""")


def find_matching_document(question: str) -> DocumentRead | None:
    with engine.connect() as connection:
        row = (
            connection.execute(FIND_DOCUMENT, {"question": question})
            .mappings()
            .one_or_none()
        )

    return DocumentRead.model_validate(row) if row is not None else None


def find_semantic_document(question: str) -> DocumentRead | None:
    query_vector = embed_question(question)

    with engine.connect() as connection:
        row = (
            connection.execute(
                text("""
                    SELECT d.id, d.title, d.text
                    FROM document_embeddings AS e
                    JOIN documents AS d ON d.id = e.document_id
                    WHERE e.model_name = :model_name
                    ORDER BY e.embedding <=> CAST(:query_vector AS vector) ASC,
                             d.id ASC
                    LIMIT 1
                """),
                {
                    "query_vector": dumps(query_vector),
                    "model_name": EMBEDDING_MODEL,
                },
            )
            .mappings()
            .one_or_none()
        )

    return DocumentRead.model_validate(row) if row is not None else None


def find_semantic_chunk(question: str) -> DocumentRead | None:
    query_vector = embed_question(question)

    with engine.connect() as connection:
        row = (
            connection.execute(
                text("""
                    SELECT d.id, d.title, c.chunk_text AS text
                    FROM document_chunks AS c
                    JOIN documents AS d ON d.id = c.document_id
                    WHERE c.model_name = :model_name
                    ORDER BY c.embedding <=> CAST(:query_vector AS vector)
                    LIMIT 1
                """),
                {
                    "query_vector": dumps(query_vector),
                    "model_name": EMBEDDING_MODEL,
                },
            )
            .mappings()
            .one_or_none()
        )

    return DocumentRead.model_validate(row) if row is not None else None
