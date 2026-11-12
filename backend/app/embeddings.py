from pathlib import Path

from dotenv import dotenv_values
from google import genai
from google.genai import errors, types

from .gemini import GeminiError

EMBEDDING_MODEL = "gemini-embedding-2"
EMBEDDING_SIZE = 768


def embed_question(question: str) -> list[float]:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    config = dotenv_values(env_path, interpolate=False)
    api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")
    if not api_key:
        raise GeminiError("Gemini API key is missing from backend/.env.")

    try:
        with genai.Client(api_key=api_key) as client:
            response = client.models.embed_content(
                model=EMBEDDING_MODEL,
                contents=f"task: question answering | query: {question}",
                config=types.EmbedContentConfig(output_dimensionality=EMBEDDING_SIZE),
            )
    except errors.APIError as error:
        raise GeminiError("Gemini could not embed the question.") from error

    embeddings = response.embeddings or []
    values = embeddings[0].values if len(embeddings) == 1 else None
    if values is None or len(values) != EMBEDDING_SIZE:
        raise GeminiError("Expected one embedding with 768 values.")

    return values
