# Part B — Semantic Search & Chunking

## How to Install
From `week2-assessment/`:
```powershell
pip install -r requirements.txt
```

## How to Run
```powershell
python part_b/b1_semantic_search.py
python part_b/b2_chunking.py
```

## Sample Output

### Task B1 (`b1_semantic_search.py`)
```text
Query: 'How do I get my money back?'
  1. [0.46xx] Cancelled orders are refunded to the original payment method.
  2. [0.41xx] Refunds are processed within 5 working days.
  3. [0.35xx] You can return any product within 30 days of delivery.

Query: 'Is my data safe?'
  1. [0.45xx] We use AES-256 encryption to protect customer data.
  2. [0.31xx] Passwords are stored as salted hashes, never in plain text.
  3. [0.27xx] Two-factor authentication can be enabled in account settings.
```

### Task B2 (`b2_chunking.py`)
For `N = 10,000` characters, `step = size - overlap`, and `chunks = 1 + ceil((N - size) / step)`:
- `(a) size=1000, overlap=0` → **10 chunks**
- `(b) size=1000, overlap=200` → **13 chunks**
- `(c) size=500, overlap=50` → **23 chunks**
