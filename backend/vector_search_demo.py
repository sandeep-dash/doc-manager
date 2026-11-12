from json import dumps
from pathlib import Path

from dotenv import dotenv_values
from google import genai
from sqlalchemy import text

from app.db import engine
from embedding_demo import embed_text


def main() -> None:
    config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
    api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("Set DOC_MANAGER_GEMINI_API_KEY in backend/.env.")

    question = "How long do staff have to request repayment for their expenses?"
    with genai.Client(api_key=api_key) as client:
        query_vector = embed_text(
            client, f"task: question answering | query: {question}"
        )

    with engine.connect() as connection:
        rows = (
            connection.execute(
                text("""
                SELECT d.id, d.title,
                       1 - (e.embedding <=> CAST(:query_vector AS vector)) AS similarity
                FROM document_embeddings AS e
                JOIN documents AS d ON d.id = e.document_id
                WHERE e.model_name = :model_name
                ORDER BY similarity DESC, d.id ASC
                LIMIT 5
            """),
                {
                    "query_vector": dumps(query_vector),
                    "model_name": "gemini-embedding-2",
                },
            )
            .mappings()
            .all()
        )

    if not rows:
        raise SystemExit("No stored embeddings found for gemini-embedding-2.")

    for row in rows:
        print(f"{row['id']}: {row['title']} | similarity={row['similarity']:.4f}")


if __name__ == "__main__":
    main()
