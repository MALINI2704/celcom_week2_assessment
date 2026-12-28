# Task B2 — Fixed-Size Character Chunking Experiment


def chunk_text(text: str, size: int, overlap: int) -> list[str]:
    """Split text into fixed-size character chunks with overlap."""
    if size <= 0:
        raise ValueError("size must be positive")
    if overlap < 0 or overlap >= size:
        raise ValueError("overlap must be >= 0 and < size")
    if not text:
        return []

    chunks: list[str] = []
    step = size - overlap
    start = 0
    while start < len(text):
        end = start + size
        chunks.append(text[start:end])
        if end >= len(text):
            break
        start += step
    return chunks


if __name__ == "__main__":
    sample_10k = "A" * 10_000
    configs = [
        (1000, 0),
        (1000, 200),
        (500, 50),
    ]
    for size, overlap in configs:
        result = chunk_text(sample_10k, size=size, overlap=overlap)
        print(f"size={size}, overlap={overlap} -> {len(result)} chunks")
