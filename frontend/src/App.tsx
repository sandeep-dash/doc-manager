import { useEffect, useState } from "react";
import DocumentDetails from "./DocumentDetails";
import AskDocument from "./AskDocument";
import CreateDocument from "./CreateDocument";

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

  function handleDocumentCreated({ id, title }: DocumentListItem) {
    setDocuments((current) => [{ id, title }, ...(current ?? [])].slice(0, 20));
    setSelectedDocumentId(id);
  }

  return (
    <main>
      <h1>Document Manager AI</h1>
      <AskDocument />
      {documents !== null && (
        <CreateDocument onCreated={handleDocumentCreated} />
      )}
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
