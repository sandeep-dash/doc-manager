import json
import re
from urllib.request import Request, urlopen


def ask(question):
    request = Request(
        "http://127.0.0.1:8001/ask?search_mode=semantic",
        method="POST",
        headers={"Content-Type": "application/json"},
        data=json.dumps({"question": question}).encode(),
    )
    with urlopen(request, timeout=60) as response:
        return json.load(response)


no_answer_cases = [
    ("off-topic question", "Which planet is closest to the Sun?"),
    ("workshop entry fee", "What is the entry fee for the community workshop?"),
]

for name, question in no_answer_cases:
    result = ask(question)
    if (
        result["answer"] != "The document does not say."
        or result["source_quote"] is not None
    ):
        raise SystemExit(f"FAIL: {name}: {result}")
    print(f"PASS: {name}")

hours_cases = [
    (
        "workshop hours",
        "What time does the community workshop open on weekdays?",
        "Community Workshop Hours",
        9,
        "The workshop opens at 9 a.m. on weekdays.",
    ),
    (
        "library hours",
        "What time does Riverside Library open on weekdays?",
        "Riverside Library Hours",
        11,
        "Riverside Library opens at 11 a.m. on weekdays.",
    ),
    (
        "workshop hours on Tuesday",
        "How early can I get into the workshop on a Tuesday?",
        "Community Workshop Hours",
        9,
        "The workshop opens at 9 a.m. on weekdays.",
    ),
]

for name, question, title, hour, passage in hours_cases:
    result = ask(question)
    quote = result["source_quote"] or ""
    time = re.compile(rf"\b{hour}(?::00)?\s*a\.?m\b", re.IGNORECASE)

    if result["document_title"] != title:
        raise SystemExit(f"FAIL: {name}: wrong source: {result['document_title']}")
    if not time.search(result["answer"]):
        raise SystemExit(f"FAIL: {name}: unexpected answer: {result['answer']}")
    if quote not in passage or not time.search(quote):
        raise SystemExit(f"FAIL: {name}: unsupported quote: {quote!r}")

    print(f"PASS: {name}")
