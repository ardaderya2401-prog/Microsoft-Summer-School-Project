# ui.py
# ─────────────────────────────────────────────────────────────
# Streamlit user interface for the Local RAG AI Assistant.
#
# Layout:
#   Sidebar  → upload documents, process them, clear database
#   Main     → question input, answer display, source chunks
# ─────────────────────────────────────────────────────────────

import streamlit as st
import os

from config import APP_TITLE, APP_ICON, DOCUMENTS_DIR
from database import init_db, delete_all_chunks, get_chunk_count, document_exists
from document_loader import load_document
from chunking import chunk_pages
from embedding import embed_text, reset_vocab
from database import insert_chunk
from retrieval import retrieve
from prompt_builder import build_prompt
from llm import generate_answer
from utils import save_uploaded_file, list_supported_files, format_source_list


# ── Page config ───────────────────────────────────────────────

def setup_page() -> None:
    st.set_page_config(
        page_title=APP_TITLE,
        page_icon=APP_ICON,
        layout="wide",
    )
    st.title(APP_TITLE)
    st.caption(
        "Upload your documents, ask questions, and get answers "
        "powered by a fully offline local LLM."
    )


# ── Sidebar ───────────────────────────────────────────────────

def render_sidebar() -> None:
    """Render the sidebar with document upload and management controls."""
    with st.sidebar:
        st.header("📂 Document Management")

        # ── Upload area ──────────────────────────────────────
        uploaded_files = st.file_uploader(
            "Upload PDF, TXT, or DOCX files",
            type=["pdf", "txt", "docx"],
            accept_multiple_files=True,
            help="Files are saved to the documents/ folder for processing.",
        )

        if uploaded_files:
            if st.button("💾 Save Uploaded Files", use_container_width=True):
                saved = []
                for f in uploaded_files:
                    dest = save_uploaded_file(f, DOCUMENTS_DIR)
                    saved.append(f.name)
                st.success(f"Saved: {', '.join(saved)}")

        st.divider()

        # ── Process button ────────────────────────────────────
        st.markdown("**Step 2 – Process & Index Documents**")
        existing_files = list_supported_files(DOCUMENTS_DIR)

        if existing_files:
            st.write(f"Files in `documents/`: {len(existing_files)}")
            for fname in existing_files:
                st.write(f"  • {fname}")
        else:
            st.info("No documents in the `documents/` folder yet.")

        if st.button("⚙️ Process Documents", use_container_width=True):
            _process_documents(existing_files)

        st.divider()

        # ── Database stats ────────────────────────────────────
        chunk_count = get_chunk_count()
        st.metric("Chunks in database", chunk_count)

        # ── Clear database ────────────────────────────────────
        if st.button("🗑️ Clear Database", use_container_width=True):
            delete_all_chunks()
            reset_vocab()
            st.warning("Database cleared.  Re-process documents to rebuild.")
            st.rerun()

        st.divider()
        st.markdown(
            "**How to use:**\n"
            "1. Upload document(s) in the uploader above\n"
            "2. Click **Save Uploaded Files**\n"
            "3. Click **Process Documents**\n"
            "4. Ask a question in the main panel\n"
        )


def _process_documents(filenames: list[str]) -> None:
    """Load, chunk, embed, and store all documents in the documents/ folder."""
    if not filenames:
        st.warning("No supported files found in the `documents/` folder.")
        return

    progress = st.progress(0, text="Starting…")
    total = len(filenames)
    new_count = 0
    skipped_count = 0

    for i, fname in enumerate(filenames):
        progress.progress((i) / total, text=f"Processing {fname}…")
        fpath = os.path.join(DOCUMENTS_DIR, fname)

        # Skip files already indexed
        if document_exists(fname):
            st.info(f"⏭ '{fname}' already in database – skipped.")
            skipped_count += 1
            continue

        try:
            # Load → chunk → embed → store
            pages  = load_document(fpath)
            chunks = chunk_pages(pages)

            for chunk in chunks:
                vector = embed_text(chunk["chunk_text"])
                insert_chunk(
                    document_name=chunk["document_name"],
                    chunk_text=chunk["chunk_text"],
                    embedding=vector,
                    page_number=chunk.get("page_number"),
                )
            new_count += 1
            st.success(f"✅ '{fname}' → {len(chunks)} chunks indexed.")
        except Exception as e:
            st.error(f"❌ Error processing '{fname}': {e}")

    progress.progress(1.0, text="Done!")
    st.info(
        f"Processed {new_count} new file(s), skipped {skipped_count} existing file(s).  "
        f"Total chunks in database: {get_chunk_count()}"
    )


# ── Main Q&A panel ────────────────────────────────────────────

def render_qa_panel() -> None:
    """Render the question input, answer, and source chunk display."""
    st.subheader("💬 Ask a Question")

    question = st.text_input(
        "Type your question here:",
        placeholder="e.g. What is Retrieval-Augmented Generation?",
    )

    col1, col2 = st.columns([1, 5])
    ask_clicked = col1.button("🔍 Ask", type="primary")

    if ask_clicked:
        if not question.strip():
            st.warning("Please enter a question before clicking Ask.")
            return

        if get_chunk_count() == 0:
            st.error(
                "The knowledge base is empty.  "
                "Please upload and process documents first (see sidebar)."
            )
            return

        with st.spinner("Searching for relevant passages…"):
            chunks = retrieve(question)

        if not chunks:
            st.warning(
                "No relevant passages found.  "
                "Try rephrasing or upload more documents."
            )
            return

        with st.spinner("Generating answer with local LLM…"):
            system_msg, user_msg = build_prompt(question, chunks)
            answer = generate_answer(system_msg, user_msg)

        # ── Answer display ────────────────────────────────────
        st.subheader("🤖 Answer")
        st.markdown(answer)

        # ── Source summary ────────────────────────────────────
        st.subheader("📌 Sources Used")
        st.markdown(format_source_list(chunks))

        # ── Retrieved chunks detail ───────────────────────────
        with st.expander("🔎 View Retrieved Passages (for transparency)"):
            for i, chunk in enumerate(chunks, start=1):
                doc  = chunk["document_name"]
                page = chunk["page_number"]
                score = chunk["score"]
                label = f"**[{i}] {doc}**"
                if page:
                    label += f"  ·  page {page}"
                label += f"  ·  similarity {score:.3f}"
                st.markdown(label)
                st.text(chunk["chunk_text"])
                st.divider()


# ── Entry point called from main.py ──────────────────────────

def run_ui() -> None:
    """Initialise the database and launch the Streamlit UI."""
    init_db()
    setup_page()
    render_sidebar()
    render_qa_panel()
