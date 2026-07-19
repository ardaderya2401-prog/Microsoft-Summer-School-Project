# document_loader.py
# ─────────────────────────────────────────────────────────────
# Reads documents from the `documents/` folder and extracts
# their text.  Supports PDF, TXT, and DOCX formats.
# Returns a list of (document_name, page_number, text) tuples.
# ─────────────────────────────────────────────────────────────

import os
from pathlib import Path
from config import DOCUMENTS_DIR


# ── Type alias for clarity ───────────────────────────────────
# Each loaded "page" is represented as a dict with three keys.
PageRecord = dict  # {"document_name": str, "page_number": int|None, "text": str}


# ── Internal loaders ─────────────────────────────────────────

def _load_pdf(filepath: str) -> list[PageRecord]:
    """
    Extract text from a PDF file page-by-page using pypdf.
    Page numbers start at 1 (matching human-readable numbering).
    """
    try:
        from pypdf import PdfReader
    except ImportError:
        raise ImportError("pypdf is required for PDF support.  Run: pip install pypdf")

    reader = PdfReader(filepath)
    doc_name = Path(filepath).name
    pages = []

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        text = text.strip()
        if text:  # skip blank pages
            pages.append({
                "document_name": doc_name,
                "page_number":   page_num,
                "text":          text,
            })

    return pages


def _load_txt(filepath: str) -> list[PageRecord]:
    """
    Load a plain-text file as a single 'page' (no page numbers).
    Tries UTF-8 first, falls back to latin-1 for legacy files.
    """
    doc_name = Path(filepath).name
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            text = f.read().strip()
    except UnicodeDecodeError:
        with open(filepath, "r", encoding="latin-1") as f:
            text = f.read().strip()

    if not text:
        return []

    return [{"document_name": doc_name, "page_number": None, "text": text}]


def _load_docx(filepath: str) -> list[PageRecord]:
    """
    Extract text from a DOCX file.  python-docx does not expose page breaks
    reliably, so the entire document is treated as one page.
    """
    try:
        import docx
    except ImportError:
        raise ImportError(
            "python-docx is required for DOCX support.  Run: pip install python-docx"
        )

    doc_name = Path(filepath).name
    document = docx.Document(filepath)
    paragraphs = [p.text.strip() for p in document.paragraphs if p.text.strip()]
    text = "\n\n".join(paragraphs)

    if not text:
        return []

    return [{"document_name": doc_name, "page_number": None, "text": text}]


# ── Public API ───────────────────────────────────────────────

# Maps file extensions → loader functions
_LOADERS = {
    ".pdf":  _load_pdf,
    ".txt":  _load_txt,
    ".docx": _load_docx,
}


def load_document(filepath: str) -> list[PageRecord]:
    """
    Load a single file and return a list of PageRecord dicts.
    Raises ValueError for unsupported file types.
    """
    ext = Path(filepath).suffix.lower()
    loader = _LOADERS.get(ext)

    if loader is None:
        raise ValueError(
            f"Unsupported file type: '{ext}'.  "
            f"Supported types: {', '.join(_LOADERS.keys())}"
        )

    pages = loader(filepath)
    print(f"[Loader] '{Path(filepath).name}' → {len(pages)} page(s) loaded.")
    return pages


def load_all_documents(folder: str = DOCUMENTS_DIR) -> list[PageRecord]:
    """
    Scan the documents/ folder and load every supported file.
    Returns a flat list of PageRecord dicts from all files combined.
    """
    if not os.path.isdir(folder):
        print(f"[Loader] Documents folder not found: {folder}")
        return []

    all_pages: list[PageRecord] = []
    found_files = [
        f for f in os.listdir(folder)
        if Path(f).suffix.lower() in _LOADERS
    ]

    if not found_files:
        print(f"[Loader] No supported documents found in: {folder}")
        return []

    for filename in found_files:
        filepath = os.path.join(folder, filename)
        try:
            pages = load_document(filepath)
            all_pages.extend(pages)
        except Exception as e:
            print(f"[Loader] ⚠ Could not load '{filename}': {e}")

    print(f"[Loader] Total pages/sections loaded: {len(all_pages)}")
    return all_pages
