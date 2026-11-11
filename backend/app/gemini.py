from pathlib import Path

from dotenv import dotenv_values
from google import genai
from google.genai import errors


class GeminiError(RuntimeError):
    pass


def _generate_text(prompt: str) -> str:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    config = dotenv_values(env_path, interpolate=False)
    api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")
    model = config.get("DOC_MANAGER_GEMINI_MODEL")

    if not api_key:
        raise GeminiError("Gemini API key is missing from backend/.env.")

    if model != "gemini-3.5-flash-lite":
        raise GeminiError("Check DOC_MANAGER_GEMINI_MODEL in backend/.env.")

    try:
        with genai.Client(api_key=api_key) as client:
            response = client.interactions.create(
                model=model,
                input=prompt,
                store=False,
            )
            generated_text = (response.output_text or "").strip()
    except errors.APIError as error:
        raise GeminiError("Gemini could not generate a response.") from error

    if not generated_text:
        raise GeminiError("Gemini returned no text.")

    return generated_text


def summarize_text(document_text: str) -> str:
    return _generate_text(
        "Summarize the document below in one sentence. "
        "Use only facts stated in the document.\n\n"
        f"{document_text}"
    )


def answer_question(document_text: str, question: str) -> str:
    return _generate_text(
        "Answer the question using only facts stated in the document. "
        "If the document does not contain the answer, reply exactly: "
        "The document does not say.\n\n"
        f"Document:\n{document_text}\n\n"
        f"Question:\n{question}"
    )
