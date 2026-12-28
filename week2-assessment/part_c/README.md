# Part C — Mini Project: Document Q&A Chatbot

A grounded RAG chatbot built with **pypdf**, **Chroma** (`all-MiniLM-L6-v2`), **Ollama**, and **Streamlit**, including **metadata filtering** (stretch goal).

## Documents Indexed (`sample_docs/`)
1. `leave_policy.pdf` (2 pages)
2. `remote_work_policy.pdf` (2 pages)
3. `it_security_policy.pdf` (2 pages)

## Chunking Justification
- **Chunk size:** `450` characters — short policy clauses fit cleanly in one chunk without mixing unrelated rules.
- **Overlap:** `80` characters — prevents cutting sentences or numbers across chunk boundaries.

## How to Install & Run
```powershell
pip install -r requirements.txt
streamlit run part_c/app.py
```

## 5-Question Test Results (4 Answerable + 1 Unanswerable)

| # | Question | Expected / Observed Result | Citation |
|---|---|---|---|
| 1 | How many days of annual leave do full-time employees receive? | 20 days of paid annual leave per year (up to 5 carry-forward). | `leave_policy.pdf` (p. 1) |
| 2 | What is the one-time home office stipend amount? | INR 25,000 one-time stipend for ergonomic gear. | `remote_work_policy.pdf` (p. 2) |
| 3 | What is the minimum password length required? | At least 14 characters (upper, lower, numbers, symbols). | `it_security_policy.pdf` (p. 1) |
| 4 | Within how many hours must a lost laptop be reported? | Within 1 hour of discovery to `security@novatech.example`. | `it_security_policy.pdf` (p. 2) |
| 5 | What is the company's dental insurance reimbursement limit? | `I don't know based on the provided documents.` | None |

## Stretch Goal: Metadata Filtering
In the Streamlit sidebar, selecting a specific file (e.g., `it_security_policy.pdf`) passes `where={"file_name": "it_security_policy.pdf"}` to Chroma. For example, asking *"What is the allowance?"* while filtered to `remote_work_policy.pdf` avoids pulling leave-policy chunks and returns the INR 1,500/month internet allowance cleanly.
