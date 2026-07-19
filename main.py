# main.py
# ─────────────────────────────────────────────────────────────
# Entry point for the Local RAG AI Assistant.
#
# Run with:
#     streamlit run main.py
# ─────────────────────────────────────────────────────────────

from ui import run_ui

if __name__ == "__main__":
    # Streamlit manages its own event loop, so we just call run_ui().
    # All initialisation (database setup, page config) happens inside.
    run_ui()
