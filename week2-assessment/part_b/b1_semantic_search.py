# Task B1 — Semantic Search from Scratch (NumPy + all-MiniLM-L6-v2)

import numpy as np
from chromadb.utils.embedding_functions import DefaultEmbeddingFunction

SENTENCES = [
    "Refunds are processed within 5 working days.",
    "We use AES-256 encryption to protect customer data.",
    "Our office is open Monday to Friday, 9 AM to 6 PM.",
    "You can return any product within 30 days of delivery.",
    "Passwords are stored as salted hashes, never in plain text.",
    "Delivery to metro cities takes 2 to 3 days.",
    "Cancelled orders are refunded to the original payment method.",
    "Two-factor authentication can be enabled in account settings.",
]

# Open-source embedding model: all-MiniLM-L6-v2 (no vector database used)
embedder = DefaultEmbeddingFunction()
SENTENCE_EMBEDDINGS = [np.array(vec, dtype=float) for vec in embedder(SENTENCES)]


def cosine_similarity(a: np.ndarray, b: np.ndarray) -> float:
    """Compute cosine similarity between two 1D NumPy vectors."""
    denom = np.linalg.norm(a) * np.linalg.norm(b)
    if denom == 0:
        return 0.0
    return float(np.dot(a, b) / denom)


def search(query: str, k: int = 3) -> list[tuple[str, float]]:
    """Return the top k most semantically similar sentences with scores."""
    query_vec = np.array(embedder([query])[0], dtype=float)
    scored = [
        (sentence, cosine_similarity(query_vec, sent_vec))
        for sentence, sent_vec in zip(SENTENCES, SENTENCE_EMBEDDINGS)
    ]
    scored.sort(key=lambda item: item[1], reverse=True)
    return scored[:k]


if __name__ == "__main__":
    queries = [
        "How do I get my money back?",
        "Is my data safe?",
    ]
    for q in queries:
        print(f"\nQuery: {q!r}")
        for rank, (sent, score) in enumerate(search(q, k=3), start=1):
            print(f"  {rank}. [{score:.4f}] {sent}")
