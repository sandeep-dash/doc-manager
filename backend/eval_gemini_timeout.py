from unittest.mock import Mock, patch

from fastapi.testclient import TestClient
from google.genai._interactions import APITimeoutError

from app import gemini
from app.main import app
from app.schemas import DocumentRead


def main() -> None:
    doc = DocumentRead(
        id=6,
        title="Cedar Library Loan Policy",
        text="Books are due in 14 days.",
    )
    config = {
        "DOC_MANAGER_GEMINI_API_KEY": "unused-test-key",
        "DOC_MANAGER_GEMINI_MODEL": "gemini-3.5-flash-lite",
    }

    with (
        patch("app.main.get_document", return_value=doc),
        patch.object(gemini, "dotenv_values", return_value=config),
        patch.object(gemini.genai, "Client") as fake_client,
        TestClient(app, raise_server_exceptions=False) as api,
    ):
        # Simulate the timeout at the same point where the real SDK call happens.
        create = fake_client.return_value.__enter__.return_value.interactions.create
        create.side_effect = APITimeoutError(request=Mock())

        response = api.post(
            "/documents/6/ask",
            json={"question": "When are books due?"},
        )

    create.assert_called_once()
    expected = {"detail": "The AI service timed out. Please try again."}
    assert response.status_code == 503, f"HTTP {response.status_code}: {response.text}"
    assert response.json() == expected, response.text
    print("PASS: Gemini timeout returns 503 with the retry message")


if __name__ == "__main__":
    main()
