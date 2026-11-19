from pathlib import Path
from typing import Any

from dotenv import dotenv_values
from google import genai
from google.genai import errors
from pydantic import BaseModel, ValidationError
from google.genai._interactions import APITimeoutError

NO_ANSWER = "The document does not say."


class GeminiError(RuntimeError):
    pass


class AnswerDraft(BaseModel):
    answer: str
    source_quote: str


def _generate_text(prompt: str, *, output_schema: dict[str, Any] | None = None) -> str:
    env_path = Path(__file__).resolve().parents[1] / ".env"
    config = dotenv_values(env_path, interpolate=False)
    api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")
    model = config.get("DOC_MANAGER_GEMINI_MODEL")

    if not api_key:
        raise GeminiError("Gemini API key is missing from backend/.env.")

    if model != "gemini-3.5-flash-lite":
        raise GeminiError("Check DOC_MANAGER_GEMINI_MODEL in backend/.env.")

    options: dict[str, Any] = {}
    if output_schema is not None:
        options["response_format"] = {
            "type": "text",
            "mime_type": "application/json",
            "schema": output_schema,
        }

    try:
        with genai.Client(api_key=api_key) as client:
            response = client.interactions.create(
                model=model,
                input=prompt,
                store=False,
                **options,
            )
            generated_text = (response.output_text or "").strip()
    except APITimeoutError as error:
        raise GeminiError("The AI service timed out. Please try again.") from error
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


def answer_question(document_text: str, question: str) -> tuple[str, str | None]:
    raw = _generate_text(
        "Answer the question using only facts in the document. "
        "Put the short answer in answer. Copy one complete supporting "
        "sentence verbatim from the document into source_quote. "
        f"If the answer is missing, set answer to '{NO_ANSWER}' "
        "and source_quote to an empty string.\n\n"
        f"Document:\n{document_text}\n\n"
        f"Question:\n{question}",
        output_schema=AnswerDraft.model_json_schema(),
    )

    try:
        draft = AnswerDraft.model_validate_json(raw)
    except ValidationError as error:
        raise GeminiError("Gemini returned an invalid answer format.") from error

    answer = draft.answer.strip()
    quote = draft.source_quote.strip()

    if not answer or answer == NO_ANSWER or not quote or quote not in document_text:
        return NO_ANSWER, None

    return answer, quote
