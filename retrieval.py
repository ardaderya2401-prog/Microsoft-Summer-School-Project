# retrieval.py
# ─────────────────────────────────────────────────────────────
# Given a user question, finds the most relevant document chunks
# stored in the SQLite database.
#
# Pipeline:
#   1. Embed the question.
#   2. Load all stored chunks + embeddings from SQLite.
#   3. Score each chunk with cosine similarity.
#   4. Return the top-K highest-scoring chunks.
# ─────────────────────────────────────────────────────────────

from config import TOP_K
from database import fetch_all_chunks
from embedding import embed_text, cosine_similarity


# ── Type alias ───────────────────────────────────────────────
RetrievedChunk = dict  # chunk dict + "score" key added


def retrieve(
    question: str,
    top_k: int = TOP_K,
) -> list[RetrievedChunk]:
    """
    Find the `top_k` chunks most relevant to `question`.

    Returns a list of chunk dicts (sorted best-first) each containing:
        document_name, page_number, chunk_text, score (float)

    Returns an empty list if the database is empty or the question is blank.
    """
    question = question.strip()
    if not question:
        print("[Retrieval] Empty question – nothing to retrieve.")
        return []

    # ── Step 1: embed the user question ──────────────────────
    query_vector = embed_text(question)
    if not query_vector:
        print("[Retrieval] Could not embed the question.")
        return []

    # ── Step 2: load stored chunks ───────────────────────────
    all_chunks = fetch_all_chunks()
    if not all_chunks:
        print("[Retrieval] Database is empty.  Please add and process documents first.")
        return []

    # ── Step 3: score every chunk ────────────────────────────
    scored: list[tuple[float, dict]] = []
    for chunk in all_chunks:
        chunk_vector = chunk.get("embedding", [])
        if not chunk_vector:
            continue
        score = cosine_similarity(query_vector, chunk_vector)
        scored.append((score, chunk))

    # ── Step 4: sort descending and take top-k ───────────────
    scored.sort(key=lambda x: x[0], reverse=True)
    top_chunks = scored[:top_k]

    results: list[RetrievedChunk] = []
    for score, chunk in top_chunks:
        results.append({
            "document_name": chunk["document_name"],
            "page_number":   chunk["page_number"],
            "chunk_text":    chunk["chunk_text"],
            "score":         round(score, 4),
        })

    return results
