# database.py
# ─────────────────────────────────────────────────────────────
# Creates and manages the SQLite database that stores document
# chunks together with their embedding vectors.
# ─────────────────────────────────────────────────────────────

import sqlite3
import os
from datetime import datetime
from config import DB_PATH
from utils import embedding_to_json, json_to_embedding


def _get_connection() -> sqlite3.Connection:
    """Open (or create) the SQLite database file and return a connection."""
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row   # lets us access columns by name
    return conn


def init_db() -> None:
    """
    Create the chunks table if it doesn't exist yet.
    Safe to call multiple times – it uses CREATE TABLE IF NOT EXISTS.
    """
    conn = _get_connection()
    try:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS chunks (
                id            INTEGER PRIMARY KEY AUTOINCREMENT,
                document_name TEXT    NOT NULL,
                page_number   INTEGER,            -- NULL for TXT/DOCX without pages
                chunk_text    TEXT    NOT NULL,
                embedding     TEXT    NOT NULL,   -- JSON-serialised float list
                created_at    TEXT    NOT NULL
            )
        """)
        conn.commit()
        print("[DB] Database initialised at:", DB_PATH)
    finally:
        conn.close()


def insert_chunk(
    document_name: str,
    chunk_text: str,
    embedding: list[float],
    page_number: int | None = None,
) -> None:
    """Insert a single chunk (with its embedding) into the database."""
    conn = _get_connection()
    try:
        conn.execute(
            """
            INSERT INTO chunks (document_name, page_number, chunk_text, embedding, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                document_name,
                page_number,
                chunk_text,
                embedding_to_json(embedding),
                datetime.utcnow().isoformat(),
            ),
        )
        conn.commit()
    finally:
        conn.close()


def fetch_all_chunks() -> list[dict]:
    """
    Return every row from the chunks table as a list of dicts.
    Each dict contains: id, document_name, page_number, chunk_text, embedding (list[float]).
    """
    conn = _get_connection()
    try:
        rows = conn.execute(
            "SELECT id, document_name, page_number, chunk_text, embedding FROM chunks"
        ).fetchall()

        chunks = []
        for row in rows:
            chunks.append({
                "id":            row["id"],
                "document_name": row["document_name"],
                "page_number":   row["page_number"],
                "chunk_text":    row["chunk_text"],
                "embedding":     json_to_embedding(row["embedding"]),
            })
        return chunks
    finally:
        conn.close()


def delete_all_chunks() -> None:
    """Remove every chunk from the database (reset the knowledge base)."""
    conn = _get_connection()
    try:
        conn.execute("DELETE FROM chunks")
        conn.commit()
        print("[DB] All chunks deleted.")
    finally:
        conn.close()


def document_exists(document_name: str) -> bool:
    """Return True if at least one chunk for this document is already stored."""
    conn = _get_connection()
    try:
        row = conn.execute(
            "SELECT 1 FROM chunks WHERE document_name = ? LIMIT 1",
            (document_name,),
        ).fetchone()
        return row is not None
    finally:
        conn.close()


def get_chunk_count() -> int:
    """Return the total number of chunks currently in the database."""
    conn = _get_connection()
    try:
        result = conn.execute("SELECT COUNT(*) FROM chunks").fetchone()
        return result[0]
    finally:
        conn.close()
