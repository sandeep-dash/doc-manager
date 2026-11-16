import { useState } from "react";

type CreatedDocument = {
  id: number;
  title: string;
};

export default function CreateDocument({
  onCreated,
}: {
  onCreated: (document: CreatedDocument) => void;
}) {
  const [title, setTitle] = useState("");
  const [text, setText] = useState("");
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  async function saveDocument() {
    const payload = { title: title.trim(), text: text.trim() };
    if (!payload.title || !payload.text || isSaving) return;

    setIsSaving(true);
    setError("");
    setMessage("");

    try {
      const response = await fetch("/api/documents", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      if (!response.ok) {
        throw new Error(`Could not save document (HTTP ${response.status}).`);
      }

      const saved: CreatedDocument = await response.json();
      onCreated(saved);
      setTitle("");
      setText("");
      setMessage(`Saved ${saved.title}.`);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Could not save document.");
    } finally {
      setIsSaving(false);
    }
  }

  return (
    <section>
      <h2>Add a document</h2>
      <form
        onSubmit={(event) => {
          event.preventDefault();
          void saveDocument();
        }}
      >
        <p>
          <label>
            Title{" "}
            <input
              value={title}
              onChange={(event) => setTitle(event.target.value)}
              maxLength={120}
              disabled={isSaving}
              required
            />
          </label>
        </p>
        <p>
          <label>
            Document text{" "}
            <textarea
              value={text}
              onChange={(event) => setText(event.target.value)}
              maxLength={12000}
              rows={4}
              disabled={isSaving}
              required
            />
          </label>
        </p>
        <button
          type="submit"
          disabled={isSaving || !title.trim() || !text.trim()}
        >
          {isSaving ? "Saving…" : "Save document"}
        </button>
      </form>
      <p role="status">{message}</p>
      {error && <p role="alert">{error}</p>}
    </section>
  );
}
