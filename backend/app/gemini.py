from pathlib import Path

from dotenv import dotenv_values
from google import genai
from google.genai import errors


class GeminiSummaryError(RuntimeError):
    pass


def summarize_text(document_text: str) -> str:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    config = dotenv_values(env_path, interpolate=False)
    api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")
    model = config.get("DOC_MANAGER_GEMINI_MODEL")

    if not api_key:
        raise GeminiSummaryError("Gemini API key is missing from backend/.env.")

    if model != "gemini-3.5-flash-lite":
        raise GeminiSummaryError("Check DOC_MANAGER_GEMINI_MODEL in backend/.env.")

    prompt = (
        "Summarize the document below in one sentence. "
        "Use only facts stated in the document.\n\n"
        f"{document_text}"
    )

    try:
        with genai.Client(api_key=api_key) as client:
            response = client.interactions.create(
                model=model,
                input=prompt,
                store=False,
            )
            summary = (response.output_text or "").strip()
    except errors.APIError as error:
        raise GeminiSummaryError("Gemini could not generate a summary.") from error

    if not summary:
        raise GeminiSummaryError("Gemini returned no summary text.")

    return summary
