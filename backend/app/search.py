from sqlalchemy import text

from .db import engine
from .schemas import DocumentRead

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
