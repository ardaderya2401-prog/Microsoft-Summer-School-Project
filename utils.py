# utils.py
# ─────────────────────────────────────────────────────────────
# Utility / helper functions used across the project.
# ─────────────────────────────────────────────────────────────

import json
import os
import re
from pathlib import Path
from config import DOCUMENTS_DIR


# ── Embedding serialisation ───────────────────────────────────

def embedding_to_json(vector: list[float]) -> str:
    """Convert a float list to a compact JSON string for SQLite storage."""
    return json.dumps(vector, separators=(",", ":"))


def json_to_embedding(json_str: str) -> list[float]:
    """Deserialise a JSON string back into a float list."""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return []


# ── File utilities ────────────────────────────────────────────

def save_uploaded_file(uploaded_file, target_dir: str = DOCUMENTS_DIR) -> str:
    """
    Save a Streamlit UploadedFile object to `target_dir`.
    Creates the directory if it does not exist.
    Returns the full path of the saved file.
    """
    os.makedirs(target_dir, exist_ok=True)
    dest_path = os.path.join(target_dir, uploaded_file.name)

    with open(dest_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    return dest_path


def list_supported_files(folder: str = DOCUMENTS_DIR) -> list[str]:
    """Return filenames (not full paths) of supported files in `folder`."""
    supported = {".pdf", ".txt", ".docx"}
    if not os.path.isdir(folder):
        return []
    return [f for f in os.listdir(folder) if Path(f).suffix.lower() in supported]


# ── Text utilities ────────────────────────────────────────────

def clean_text(text: str) -> str:
    """
    Light-touch text cleaning:
    - collapse multiple blank lines into one
    - strip leading/trailing whitespace
    - remove non-printable control characters
    """
    # Remove control chars except newlines and tabs
    text = re.sub(r"[^\S\n\t]+", " ", text)          # collapse runs of spaces
    text = re.sub(r"\n{3,}", "\n\n", text)             # max two blank lines
    text = re.sub(r"[^\x09\x0A\x0D\x20-\x7E\u00A0-\uFFFF]", "", text)  # non-printable
    return text.strip()


# ── Citation formatting ───────────────────────────────────────

def format_citation(document_name: str, page_number: int | None) -> str:
    """
    Build a human-readable citation string.
    Examples:
        format_citation("manual.pdf", 3)   → "manual.pdf, page 3"
        format_citation("notes.txt", None) → "notes.txt"
    """
    if page_number is not None:
        return f"{document_name}, page {page_number}"
    return document_name


def format_source_list(chunks: list[dict]) -> str:
    """
    Build a bullet-list string of unique sources from retrieved chunks.
    Useful for displaying "Sources used:" in the UI.
    """
    seen = set()
    lines = []
    for chunk in chunks:
        citation = format_citation(
            chunk.get("document_name", "Unknown"),
            chunk.get("page_number"),
        )
        if citation not in seen:
            seen.add(citation)
            lines.append(f"• {citation}")
    return "\n".join(lines) if lines else "No sources."
