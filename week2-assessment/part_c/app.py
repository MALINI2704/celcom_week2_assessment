"""Part C — Streamlit Document Q&A RAG Chatbot."""

import html
import sys
from pathlib import Path

import requests
import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

from rag_engine import (  # noqa: E402
    OLLAMA_MODEL,
    ask_question,
    ensure_indexed,
    index_pdfs,
    list_indexed_files,
)

TEST_QUESTIONS = [
    "How many days of annual leave do full-time employees receive?",
    "What is the one-time home office stipend amount?",
    "What is the minimum password length required?",
    "Within how many hours must a lost laptop be reported?",
    "What is the company's dental insurance reimbursement limit?",  # Not in docs
]

st.set_page_config(page_title="Document Q&A RAG Chatbot", page_icon="📚", layout="centered")

st.markdown(
    """
    <style>
    .rag-hero {
        background: linear-gradient(135deg, #0F172A 0%, #1E3A8A 60%, #0D9488 100%);
        color: #FFFFFF;
        padding: 22px 26px;
        border-radius: 16px;
        margin-bottom: 18px;
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.14);
    }
    .rag-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.16);
        color: #CCFBF1;
        font-size: 12px;
        font-weight: 600;
        padding: 4px 10px;
        border-radius: 999px;
        margin-bottom: 8px;
    }
    .cite-pill {
        display: inline-block;
        background: #E0F2FE;
        color: #0369A1;
        font-size: 12px;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
        margin-right: 6px;
        margin-top: 6px;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    f"""
    <div class="rag-hero">
        <div class="rag-pill">Chroma + all-MiniLM-L6-v2 + Ollama ({html.escape(OLLAMA_MODEL)})</div>
        <h2 style="margin:0 0 4px 0;">Document Q&A Chatbot</h2>
        <p style="margin:0;color:#CBD5E1;font-size:14px;">Ask questions about company policies with grounded answers and page citations.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

chunk_count = ensure_indexed()

with st.sidebar:
    st.header("Knowledge Base")
    st.caption(f"Indexed chunks: **{chunk_count}** across {len(list_indexed_files())} PDFs")

    # Stretch Goal: Metadata filtering by document
    doc_options = ["All Documents"] + list_indexed_files()
    selected_doc = st.selectbox("Filter by Document (Stretch)", options=doc_options)

    if st.button("Re-index PDFs", use_container_width=True):
        with st.spinner("Re-indexing PDFs..."):
            new_count = index_pdfs()
        st.success(f"Indexed {new_count} chunks.")

    st.markdown("---")
    st.markdown("**5 Quick Test Questions**")
    for i, q in enumerate(TEST_QUESTIONS, start=1):
        label = f"Q{i}: {q[:34]}..."
        if st.button(label, key=f"qbtn_{i}", use_container_width=True):
            st.session_state["pending_question"] = q

if "messages" not in st.session_state:
    st.session_state["messages"] = []

# Render chat history
for msg in st.session_state["messages"]:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg.get("citations"):
            pills = "".join(f'<span class="cite-pill">{html.escape(c)}</span>' for c in msg["citations"])
            st.markdown(pills, unsafe_allow_html=True)
        if msg.get("chunks"):
            with st.expander("Retrieved Sources"):
                for ch in msg["chunks"]:
                    st.markdown(f"**{ch['file_name']} — Page {ch['page']}** (L2: `{ch['distance']}`)")
                    st.caption(ch["text"])

user_input = st.chat_input("Ask a question about the policy PDFs...")
question = st.session_state.pop("pending_question", None) or user_input

if question:
    st.session_state["messages"].append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        try:
            with st.spinner("Searching documents and generating answer..."):
                res = ask_question(question, top_k=3, file_filter=selected_doc)
            st.markdown(res["answer"])
            if res["citations"]:
                pills = "".join(f'<span class="cite-pill">{html.escape(c)}</span>' for c in res["citations"])
                st.markdown(pills, unsafe_allow_html=True)
            if res["chunks"]:
                with st.expander("Retrieved Sources"):
                    for ch in res["chunks"]:
                        st.markdown(f"**{ch['file_name']} — Page {ch['page']}** (L2: `{ch['distance']}`)")
                        st.caption(ch["text"])
            st.session_state["messages"].append(
                {
                    "role": "assistant",
                    "content": res["answer"],
                    "citations": res["citations"],
                    "chunks": res["chunks"],
                }
            )
        except requests.RequestException as err:
            st.error(f"Could not reach Ollama: {err}")
