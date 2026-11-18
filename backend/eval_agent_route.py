import subprocess
import sys

cases = [
    ("greeting skips search", "Hello!", False),
    (
        "library question uses search",
        "Hello! How long can I keep a borrowed book from Cedar Library?",
        True,
    ),
]

for label, prompt, should_search in cases:
    run = subprocess.run(
        [sys.executable, "backend/langgraph_demo.py", prompt],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        timeout=90,
    )

    lines = run.stdout.splitlines()
    if run.returncode != 0 or "[graph] decide" not in lines:
        raise SystemExit(f"ERROR: {label}\n{run.stdout}")

    called_search = any(line.startswith("[tool] search_documents(") for line in lines)
    if called_search != should_search:
        raise SystemExit(f"FAIL: {label}\n{run.stdout}")

    print(f"PASS: {label}")
