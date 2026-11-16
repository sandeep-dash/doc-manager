def split_text(text: str, size: int = 1000, overlap: int = 150) -> list[str]:
    if not 0 <= overlap < size:
        raise ValueError("Overlap must be nonnegative and smaller than size.")

    chunks: list[str] = []
    start = 0

    while start < len(text):
        end = min(start + size, len(text))
        chunk = text[start:end].strip()
        if chunk:
            chunks.append(chunk)
        if end == len(text):
            break
        start = end - overlap

    return chunks
