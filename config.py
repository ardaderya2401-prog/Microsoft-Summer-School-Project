# config.py
# ─────────────────────────────────────────────────────────────
# Central place for ALL project settings.
# Change values here and every module picks them up automatically.
# ─────────────────────────────────────────────────────────────

import os

# ── Paths ────────────────────────────────────────────────────
BASE_DIR       = os.path.dirname(os.path.abspath(__file__))
DOCUMENTS_DIR  = os.path.join(BASE_DIR, "documents")   # drop your PDFs / TXTs here
DATA_DIR       = os.path.join(BASE_DIR, "data")
DB_PATH        = os.path.join(DATA_DIR, "rag_database.db")

# ── Chunking ─────────────────────────────────────────────────
CHUNK_SIZE     = 500    # target characters per chunk
CHUNK_OVERLAP  = 50     # characters shared between consecutive chunks

# ── Retrieval ────────────────────────────────────────────────
TOP_K          = 4      # how many chunks to return per query

# ── Models (Microsoft Foundry Local) ─────────────────────────
# These are the model aliases used by the Foundry Local SDK.
# Swap them for any model available on your machine.
EMBEDDING_MODEL = "qwen3-embedding-0.6b"   # compact, fast embedding model
LLM_MODEL       = "phi-3.5-mini"           # small but capable chat model

# ── UI ───────────────────────────────────────────────────────
APP_TITLE = "📚 Local RAG AI Assistant"
APP_ICON  = "📚"
