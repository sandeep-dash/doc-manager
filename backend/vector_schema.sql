CREATE TABLE IF NOT EXISTS document_embeddings (
    document_id BIGINT PRIMARY KEY REFERENCES documents(id) ON DELETE CASCADE,
    model_name TEXT NOT NULL,
    embedding vector(768) NOT NULL
);