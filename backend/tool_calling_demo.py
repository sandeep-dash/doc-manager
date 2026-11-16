from argparse import ArgumentParser
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types
from os import getenv


def search_documents(question: str) -> str:
    """Find a relevant passage in the saved policy documents."""
    from app.search import find_semantic_chunk

    print(f"[tool] search_documents({question!r})", flush=True)
    match = find_semantic_chunk(question)

    if match is None:
        return "No policy passage was found."

    print(f"[match] {match.title} (#{match.id})", flush=True)
    return f"Source: {match.title}\nPassage: {match.text}"


def main() -> None:
    parser = ArgumentParser(description="Try Gemini tool calling.")
    parser.add_argument("message")
    args = parser.parse_args()

    load_dotenv(Path(__file__).resolve().with_name(".env"))

    api_key = getenv("DOC_MANAGER_GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("DOC_MANAGER_GEMINI_API_KEY is missing from backend/.env.")

    with genai.Client(api_key=api_key) as client:

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=args.message,
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Use search_documents once for questions about saved policies. "
                    "Answer policy questions from the returned passage and quote "
                    "the sentence that supports the answer. If the passage lacks "
                    "the answer, say 'The document does not say.' "
                    "Reply directly to greetings and small talk."
                ),
                tools=[search_documents],
                tool_config=types.ToolConfig(
                    function_calling_config=types.FunctionCallingConfig(mode="AUTO"),
                ),
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    maximum_remote_calls=2,
                ),
            ),
        )

    print(response.text or "Gemini returned no final text.")


if __name__ == "__main__":
    main()
