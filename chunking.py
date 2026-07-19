# chunking.py
# ─────────────────────────────────────────────────────────────
# Splits long document text into smaller, overlapping chunks
# so the embedding model can represent each piece accurately.
# ─────────────────────────────────────────────────────────────

from config import CHUNK_SIZE, CHUNK_OVERLAP


# ── Type alias ───────────────────────────────────────────────
ChunkRecord = dict  # {"document_name", "page_number", "chunk_text", "chunk_index"}


def split_text(
    text: str,
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[str]:
    """
    Split `text` into chunks of up to `chunk_size` characters.
    Consecutive chunks share `chunk_overlap` characters so that
    important information near a boundary is not lost.

    Strategy: prefer splitting on sentence boundaries (". ") inside
    each window so chunks end naturally.  Falls back to hard cuts if
    no good boundary is found.
    """
    if not text:
        return []

    chunks: list[str] = []
    start = 0
    text_length = len(text)

    while start < text_length:
        end = start + chunk_size

        if end >= text_length:
            # Last chunk – take whatever remains
            chunk = text[start:].strip()
        else:
            # Try to end the chunk at the last sentence boundary in the window
            # so we don't cut words in half
            boundary = text.rfind(". ", start, end)
            if boundary != -1 and boundary > start + chunk_size // 2:
                # Include the period, then move one position past it
                end = boundary + 1
            chunk = text[start:end].strip()

        if chunk:
            chunks.append(chunk)

        # Move forward by chunk_size - overlap so adjacent chunks share context
        start += max(chunk_size - chunk_overlap, 1)

    return chunks


def chunk_pages(
    pages: list[dict],
    chunk_size: int = CHUNK_SIZE,
    chunk_overlap: int = CHUNK_OVERLAP,
) -> list[ChunkRecord]:
    """
    Take a list of PageRecord dicts (from document_loader) and return
    a flat list of ChunkRecord dicts ready for embedding and storage.

    Each ChunkRecord carries:
        document_name  – original filename
        page_number    – page it came from (may be None)
        chunk_text     – the actual text
        chunk_index    – position of this chunk within the page (0-based)
    """
    all_chunks: list[ChunkRecord] = []

    for page in pages:
        doc_name    = page.get("document_name", "unknown")
        page_number = page.get("page_number")
        text        = page.get("text", "").strip()

        if not text:
            continue

        text_chunks = split_text(text, chunk_size, chunk_overlap)

        for idx, chunk_text in enumerate(text_chunks):
            all_chunks.append({
                "document_name": doc_name,
                "page_number":   page_number,
                "chunk_text":    chunk_text,
                "chunk_index":   idx,
            })

    print(f"[Chunker] Created {len(all_chunks)} chunks from {len(pages)} page(s).")
    return all_chunks
