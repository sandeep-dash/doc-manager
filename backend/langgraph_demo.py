from argparse import ArgumentParser
from os import getenv
from pathlib import Path
from typing import TypedDict

from dotenv import load_dotenv
from google import genai
from google.genai import types
from langgraph.graph import END, START, StateGraph

from tool_calling_demo import search_documents


class State(TypedDict, total=False):
    question: str
    query: str
    passage: str
    answer: str
    quote: str | None


def build_workflow(client: genai.Client):
    def decide(state: State):
        print("[graph] decide", flush=True)
        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=state["question"],
            config=types.GenerateContentConfig(
                system_instruction=(
                    "Request search_documents for questions about saved policies. "
                    "Reply directly to greetings and small talk."
                ),
                tools=[search_documents],
                automatic_function_calling=types.AutomaticFunctionCallingConfig(
                    disable=True,
                ),
            ),
        )

        calls = response.function_calls or []
        if not calls:
            return {"answer": response.text or "Gemini returned no text."}

        call = calls[0]
        query = (call.args or {}).get("question")
        if (
            call.name != "search_documents"
            or not isinstance(query, str)
            or not query.strip()
        ):
            raise ValueError("Gemini returned an invalid search request.")
        return {"query": query}

    def search(state: State):
        print("[graph] search", flush=True)
        return {"passage": search_documents(state["query"])}

    def answer(state: State):
        from app.gemini import answer_question

        print("[graph] answer", flush=True)
        result, quote = answer_question(state["passage"], state["question"])
        return {"answer": result, "quote": quote}

    def route(state: State):
        return "search" if state.get("query") else END

    graph = StateGraph(State)
    graph.add_node("decide", decide)
    graph.add_node("search", search)
    graph.add_node("answer", answer)
    graph.add_edge(START, "decide")
    graph.add_conditional_edges("decide", route, ["search", END])
    graph.add_edge("search", "answer")
    graph.add_edge("answer", END)
    return graph.compile()


def main() -> None:
    parser = ArgumentParser()
    parser.add_argument("message")
    args = parser.parse_args()

    load_dotenv(Path(__file__).resolve().with_name(".env"))
    api_key = getenv("DOC_MANAGER_GEMINI_API_KEY")
    if not api_key:
        raise SystemExit("DOC_MANAGER_GEMINI_API_KEY is missing from backend/.env.")

    with genai.Client(api_key=api_key) as client:
        result = build_workflow(client).invoke({"question": args.message})

    print(result["answer"])
    if result.get("quote"):
        print(f'Source quote: {result["quote"]}')


if __name__ == "__main__":
    main()
