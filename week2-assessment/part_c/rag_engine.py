"""Part C — Document Q&A RAG Engine (pypdf + Chroma + Ollama)."""

import os
import re
from pathlib import Path
from typing import Any

import chromadb
import requests
from dotenv import load_dotenv
from pypdf import PdfReader

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")

DOCS_DIR = Path(__file__).resolve().parent / "sample_docs"
CHROMA_DIR = Path(__file__).resolve().parent / "chroma_db"
COLLECTION_NAME = "week2_docs"

# Chunking parameters (justified in README.md)
CHUNK_SIZE = 450
CHUNK_OVERLAP = 80
MAX_L2_DISTANCE = 1.60
FALLBACK_REPLY = "I don't know based on the provided documents."


def clean_text(text: str) -> str:
    """Collapse extra whitespace and newlines from PDF extraction."""
    return re.sub(r"\s+", " ", text).strip()


def chunk_text(text: str, size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[str]:
    """Split text into fixed-size overlapping character chunks."""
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


def get_collection() -> chromadb.Collection:
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    return client.get_or_create_collection(name=COLLECTION_NAME)


def index_pdfs(docs_dir: Path = DOCS_DIR) -> int:
    """Read all PDFs in docs_dir, chunk them, and store in Chroma with metadata."""
    client = chromadb.PersistentClient(path=str(CHROMA_DIR))
    try:
        client.delete_collection(name=COLLECTION_NAME)
    except Exception:
        pass
    collection = client.create_collection(name=COLLECTION_NAME)

    ids: list[str] = []
    documents: list[str] = []
    metadatas: list[dict[str, Any]] = []

    pdf_files = sorted(docs_dir.glob("*.pdf"))
    for pdf_path in pdf_files:
        reader = PdfReader(str(pdf_path))
        for page_idx, page in enumerate(reader.pages, start=1):
            cleaned = clean_text(page.extract_text() or "")
            if not cleaned:
                continue
            for chunk_idx, chunk in enumerate(chunk_text(cleaned)):
                doc_id = f"{pdf_path.name}_p{page_idx}_c{chunk_idx}"
                ids.append(doc_id)
                documents.append(chunk)
                metadatas.append({"file_name": pdf_path.name, "page": page_idx})

    if documents:
        collection.add(ids=ids, documents=documents, metadatas=metadatas)
    return len(documents)


def ensure_indexed() -> int:
    """Index sample PDFs if the Chroma collection is empty."""
    collection = get_collection()
    count = collection.count()
    if count == 0:
        return index_pdfs()
    return count


def list_indexed_files() -> list[str]:
    """Return sorted unique PDF filenames available in sample_docs."""
    return sorted(p.name for p in DOCS_DIR.glob("*.pdf"))


def ask_question(
    question: str,
    top_k: int = 3,
    file_filter: str | None = None,
) -> dict[str, Any]:
    """Retrieve top-k chunks from Chroma and generate a grounded answer via Ollama."""
    ensure_indexed()
    collection = get_collection()

    query_kwargs: dict[str, Any] = {
        "query_texts": [question],
        "n_results": top_k,
        "include": ["documents", "metadatas", "distances"],
    }
    if file_filter and file_filter != "All Documents":
        query_kwargs["where"] = {"file_name": file_filter}

    results = collection.query(**query_kwargs)
    docs = results["documents"][0] if results["documents"] else []
    metas = results["metadatas"][0] if results["metadatas"] else []
    dists = results["distances"][0] if results["distances"] else []

    if not docs or min(dists) > MAX_L2_DISTANCE:
        return {"answer": FALLBACK_REPLY, "citations": [], "chunks": []}

    context_blocks = []
    citations = []
    retrieved = []
    for doc, meta, dist in zip(docs, metas, dists):
        cite = f"{meta['file_name']} (p. {meta['page']})"
        if cite not in citations:
            citations.append(cite)
        context_blocks.append(f"[Source: {cite}]\n{doc}")
        retrieved.append({"file_name": meta["file_name"], "page": meta["page"], "distance": round(dist, 3), "text": doc})

    system_prompt = (
        "You are a strict document Q&A assistant. Answer ONLY using the provided context.\n"
        "Include inline citations like (leave_policy.pdf, p. 1).\n"
        f'If the answer is not clearly stated in the context, reply with EXACTLY: "{FALLBACK_REPLY}"'
    )
    user_prompt = f"Context:\n" + "\n\n".join(context_blocks) + f"\n\nQuestion: {question}"

    resp = requests.post(
        f"{OLLAMA_URL}/api/chat",
        json={
            "model": OLLAMA_MODEL,
            "stream": False,
            "options": {"temperature": 0.1},
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
        },
        timeout=180,
    )
    resp.raise_for_status()
    answer = resp.json()["message"]["content"].strip()

    if FALLBACK_REPLY.lower() in answer.lower():
        return {"answer": FALLBACK_REPLY, "citations": [], "chunks": retrieved}

    return {"answer": answer, "citations": citations, "chunks": retrieved}
