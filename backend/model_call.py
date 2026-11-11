from pathlib import Path

from dotenv import dotenv_values
from google import genai

config = dotenv_values(Path(__file__).with_name(".env"), interpolate=False)
api_key = config.get("DOC_MANAGER_GEMINI_API_KEY")
model = config.get("DOC_MANAGER_GEMINI_MODEL")

if not api_key or api_key == "PASTE_YOUR_KEY_HERE":
    raise SystemExit("Set DOC_MANAGER_GEMINI_API_KEY in backend/.env.")

if model != "gemini-3.5-flash-lite":
    raise SystemExit(
        "Set DOC_MANAGER_GEMINI_MODEL=gemini-3.5-flash-lite in backend/.env."
    )

policy = (
    "Employees must submit travel reimbursement claims within 30 days of returning. "
    "Receipts are required for expenses over ₹1,000."
)

client = genai.Client(api_key=api_key)
response = client.interactions.create(
    model=model,
    input=f"Summarize this fictional travel policy in one sentence:\n\n{policy}",
    store=False,
)

print(response.output_text)
