# Week 2 Assessment — RAG & Knowledge-Based AI

A hands-on implementation of **semantic search from scratch**, **text chunking experiments**, and a **grounded Document Q&A RAG Chatbot** powered by **ChromaDB**, **all-MiniLM-L6-v2**, **Ollama**, and **Streamlit**.

---

## Repository Structure

```text
celcom-week2-assessment/
├── README.md
├── requirements.txt
├── part_b/
│   ├── README.md
│   ├── b1_semantic_search.py    # Semantic search from scratch (NumPy + all-MiniLM-L6-v2)
│   └── b2_chunking.py           # Fixed-size character chunking experiment
└── part_c/
    ├── README.md
    ├── generate_sample_pdfs.py  # Generates the 3 sample policy PDFs
    ├── sample_docs/             # leave_policy.pdf, remote_work_policy.pdf, it_security_policy.pdf
    ├── rag_engine.py            # PDF extraction, chunking, Chroma indexing, grounded Ollama Q&A
    └── app.py                   # Streamlit chat UI with citations & document filter
```

---

## Tech Stack

- **Language:** Python 3.10+
- **Embeddings:** `all-MiniLM-L6-v2` (open-source, local)
- **Vector Database:** ChromaDB (`chromadb`)
- **LLM:** Ollama (`qwen2.5-coder:3b`, local — no external API keys required)
- **PDF Parsing:** `pypdf`
- **UI:** Streamlit

---

## Setup Instructions

1. **Create and activate a virtual environment:**
   ```powershell
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1
   ```

2. **Install dependencies:**
   ```powershell
   pip install -r requirements.txt
   ```

3. **Configure environment variables:**
   Create a `.env` file (never commit it to Git):
   ```env
   OLLAMA_URL=http://localhost:11434
   OLLAMA_MODEL=qwen2.5-coder:3b
   ```

4. **Ensure Ollama is running** with your model available:
   ```powershell
   ollama list
   ```

---

## Part B — Semantic Search & Chunking

### 1. Run Semantic Search from Scratch (`b1_semantic_search.py`)
Embeds 8 sentences using `all-MiniLM-L6-v2` (without a vector database) and ranks them using a custom NumPy `cosine_similarity(a, b)` function:
```powershell
python part_b/b1_semantic_search.py
```

**Sample Output:**
- Query: `"How do I get my money back?"` → Top match: *Cancelled orders are refunded to the original payment method.* (`0.4466`)
- Query: `"Is my data safe?"` → Top match: *We use AES-256 encryption to protect customer data.* (`0.4008`)

### 2. Run Chunking Experiment (`b2_chunking.py`)
Splits a 10,000-character text using `chunk_text(text, size, overlap)`:
```powershell
python part_b/b2_chunking.py
```

**Results:**
- `size=1000, overlap=0` → **10 chunks**
- `size=1000, overlap=200` → **13 chunks**
- `size=500, overlap=50` → **23 chunks**

---

## Part C — Document Q&A RAG Chatbot

### Run the App
```powershell
streamlit run part_c/app.py
```

### Chunking Strategy
- **Chunk Size:** `450` characters — keeps individual policy rules focused and self-contained for accurate retrieval.
- **Overlap:** `80` characters — prevents sentences or numbers from being cut in half across chunk boundaries.

### Features
- Indexes 3 multi-page PDFs (`leave_policy.pdf`, `remote_work_policy.pdf`, `it_security_policy.pdf`) in **ChromaDB** with `file_name` and `page` metadata.
- Retrieves top-3 relevant chunks and generates grounded answers with **inline citations** (`file_name`, `page`).
- Refuses out-of-scope questions safely with: `"I don't know based on the provided documents."`
- **Stretch Goal (Metadata Filtering):** Sidebar dropdown filters retrieval to a specific PDF (`where={"file_name": ...}`), improving precision when questions share generic terms across documents.

### 5-Question Test Results

| # | Question | Result | Citation |
|---|---|---|---|
| 1 | How many days of annual leave do full-time employees receive? | 20 days of paid annual leave per year (up to 5 carry-forward). | `leave_policy.pdf` (p. 1) |
| 2 | What is the one-time home office stipend amount? | INR 25,000 one-time stipend for ergonomic gear. | `remote_work_policy.pdf` (p. 2) |
| 3 | What is the minimum password length required? | At least 14 characters (upper, lower, numbers, symbols). | `it_security_policy.pdf` (p. 1) |
| 4 | Within how many hours must a lost laptop be reported? | Within 1 hour of discovery to `security@novatech.example`. | `it_security_policy.pdf` (p. 2) |
| 5 | What is the company's dental insurance reimbursement limit? | `I don't know based on the provided documents.` | None |
