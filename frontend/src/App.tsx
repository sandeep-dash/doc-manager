import { useEffect, useState } from "react";
import DocumentDetails from "./DocumentDetails";
import AskDocument from "./AskDocument";

type DocumentListItem = {
  id: number;
  title: string;
};

export default function App() {
  const [documents, setDocuments] = useState<DocumentListItem[] | null>(null);
  const [error, setError] = useState("");
  const [selectedDocumentId, setSelectedDocumentId] = useState<number | null>(
    null,
  );

  useEffect(() => {
    const controller = new AbortController();

    async function loadDocuments() {
      try {
        const response = await fetch("/api/documents?limit=20", {
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(
            `Could not load documents (HTTP ${response.status}).`,
          );
        }

        const data: DocumentListItem[] = await response.json();
        setDocuments(data);
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(
            err instanceof Error ? err.message : "Could not load documents.",
          );
        }
      }
    }

    void loadDocuments();
    return () => controller.abort();
  }, []);

  return (
    <main>
      <h1>Document Manager AI</h1>
      <AskDocument />
      <h2>Saved documents</h2>

      {error ? (
        <p role="alert">{error}</p>
      ) : documents === null ? (
        <p>Loading documents…</p>
      ) : documents.length === 0 ? (
        <p>No documents yet.</p>
      ) : (
        <ul>
          {documents.map((document) => (
            <li key={document.id}>
              <button
                type="button"
                onClick={() => setSelectedDocumentId(document.id)}
              >
                {document.title} (#{document.id})
              </button>
            </li>
          ))}
        </ul>
      )}
      {selectedDocumentId !== null && (
        <DocumentDetails
          key={selectedDocumentId}
          documentId={selectedDocumentId}
        />
      )}
    </main>
  );
}
