from math import sqrt
from pathlib import Path

from dotenv import dotenv_values
from google import genai
from google.genai import types


def embed_text(client: genai.Client, content: str) -> list[float]:
    response = client.models.embed_content(
        model="gemini-embedding-2",
        contents=content,
        config=types.EmbedContentConfig(output_dimensionality=768),
    )

    embeddings = response.embeddings or []
    if len(embeddings) != 1:
        raise RuntimeError("Expected one embedding.")

    values = embeddings[0].values
    if values is None or len(values) != 768:
        raise RuntimeError("Expected an embedding with 768 numbers.")

    return values


def cosine_similarity(left: list[float], right: list[float]) -> float:
    dot_product = sum(a * b for a, b in zip(left, right, strict=True))
    left_length = sqrt(sum(a * a for a in left))
    right_length = sqrt(sum(b * b for b in right))
    return dot_product / (left_length * right_length)


def main() -> None:
    config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
    api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")

    if not api_key:
        raise SystemExit("Set DOC_MANAGER_GEMINI_API_KEY in backend/.env.")

    question = "How long do staff have to request repayment for their expenses?"
    travel_policy = (
        "title: Atlas Travel Policy | text: "
        "Employees must submit reimbursement claims within 30 days."
    )
    visitor_policy = (
        "title: Orion Visitor Policy | text: "
        "Orion visitors collect their badge at reception before entering the building."
    )

    with genai.Client(api_key=api_key) as client:
        question_vector = embed_text(
            client, f"task: question answering | query: {question}"
        )
        travel_vector = embed_text(client, travel_policy)
        visitor_vector = embed_text(client, visitor_policy)

    print(f"Question: {question}")
    print(f"Embedding size: {len(question_vector)}")
    print(
        f"Atlas Travel Policy:   {cosine_similarity(question_vector, travel_vector):.4f}"
    )
    print(
        f"Orion Visitor Policy:  {cosine_similarity(question_vector, visitor_vector):.4f}"
    )


if __name__ == "__main__":
    main()
