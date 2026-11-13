import { useEffect, useState } from "react";
import AskDocument from "./AskDocument";

type DocumentDetail = {
  id: number;
  title: string;
  text: string;
};

export default function DocumentDetails({
  documentId,
}: {
  documentId: number;
}) {
  const [detail, setDetail] = useState<DocumentDetail | null>(null);
  const [error, setError] = useState("");

  useEffect(() => {
    const controller = new AbortController();

    async function loadDocument() {
      try {
        const response = await fetch(`/api/documents/${documentId}`, {
          signal: controller.signal,
        });

        if (!response.ok) {
          throw new Error(`Could not load document (HTTP ${response.status}).`);
        }

        const data: DocumentDetail = await response.json();
        if (!controller.signal.aborted) setDetail(data);
      } catch (err) {
        if (!controller.signal.aborted) {
          setError(
            err instanceof Error ? err.message : "Could not load document.",
          );
        }
      }
    }

    void loadDocument();
    return () => controller.abort();
  }, [documentId]);

  if (error) return <p role="alert">{error}</p>;
  if (!detail) return <p role="status">Loading document…</p>;

  return (
    <section>
      <h2>{detail.title}</h2>
      <p style={{ whiteSpace: "pre-wrap" }}>{detail.text}</p>
      <AskDocument documentId={detail.id} />
    </section>
  );
}
