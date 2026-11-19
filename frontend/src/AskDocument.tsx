import { useState } from "react";

type DocumentAnswer = {
  document_id: number;
  document_title: string;
  answer: string;
  source_quote: string | null;
};

export default function AskDocument({ documentId }: { documentId?: number }) {
  const endpoint =
    documentId === undefined
      ? "/api/ask?search_mode=semantic"
      : `/api/documents/${documentId}/ask`;

  const [question, setQuestion] = useState("");
  const [result, setResult] = useState<DocumentAnswer | null>(null);
  const [isAsking, setIsAsking] = useState(false);
  const [error, setError] = useState("");

  async function askQuestion() {
    const trimmedQuestion = question.trim();
    if (!trimmedQuestion || isAsking) return;

    setIsAsking(true);
    setError("");
    setResult(null);

    try {
      const response = await fetch(endpoint, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question: trimmedQuestion }),
      });

      if (!response.ok) {
        const fallback = `Could not get an answer (HTTP ${response.status}).`;
        const body: { detail?: unknown } | null = await response
          .json()
          .catch(() => null);

        const detail = body?.detail;
        throw new Error(
          typeof detail === "string" && detail.trim() ? detail : fallback,
        );
      }

      const data: DocumentAnswer = await response.json();
      setResult(data);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not get an answer.");
    } finally {
      setIsAsking(false);
    }
  }

  return (
    <section>
      {documentId === undefined ? (
        <h2>Ask across documents</h2>
      ) : (
        <h3>Ask this document</h3>
      )}

      <form
        onSubmit={(event) => {
          event.preventDefault();
          void askQuestion();
        }}
      >
        <label>
          Question{" "}
          <input
            value={question}
            onChange={(event) => setQuestion(event.target.value)}
            maxLength={500}
            disabled={isAsking}
            required
          />
        </label>{" "}
        <button type="submit" disabled={isAsking || !question.trim()}>
          {isAsking ? "Asking…" : "Ask"}
        </button>
      </form>

      {isAsking && <p role="status">Looking for an answer…</p>}
      {error && <p role="alert">{error}</p>}

      <div aria-live="polite">
        {result && (
          <>
            <p>
              <strong>Answer:</strong> {result.answer}
            </p>
            {result.source_quote && (
              <>
                <p>
                  <strong>Source:</strong> {result.document_title}
                </p>
                <blockquote>{result.source_quote}</blockquote>
              </>
            )}
          </>
        )}
      </div>
    </section>
  );
}
