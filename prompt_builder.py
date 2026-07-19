# prompt_builder.py
# ─────────────────────────────────────────────────────────────
# Builds the final prompt that is sent to the local LLM.
#
# Prompt structure:
#   ┌──────────────────────────────────────────────────────────┐
#   │  SYSTEM MESSAGE                                          │
#   │  – role & ground rules for the model                    │
#   ├──────────────────────────────────────────────────────────┤
#   │  USER MESSAGE                                            │
#   │  – retrieved context (numbered passages)                 │
#   │  – the user's actual question                            │
#   └──────────────────────────────────────────────────────────┘
# ─────────────────────────────────────────────────────────────

# ── System prompt ────────────────────────────────────────────
# This tells the model how to behave.  Edit this to tune tone/style.
SYSTEM_PROMPT = """You are a helpful Q&A assistant.
You answer questions ONLY using the information provided in the context passages below.

Rules you must follow:
1. Base your answer entirely on the provided context.  Do NOT use outside knowledge.
2. If the answer is not present in the context, say exactly:
   "I'm sorry, this information is not available in the uploaded documents."
3. Always cite the source of your answer.  When possible, mention the document name
   and page number in the format: (Source: <document_name>, page <page_number>).
4. Be concise and clear.  Avoid unnecessary padding.
5. If multiple passages support the answer, synthesise them and cite each source."""


def build_prompt(
    question: str,
    retrieved_chunks: list[dict],
) -> tuple[str, str]:
    """
    Assemble the system message and user message for the chat completion.

    Parameters
    ----------
    question : str
        The user's question.
    retrieved_chunks : list[dict]
        List of chunk dicts returned by retrieval.retrieve().
        Each dict must have: chunk_text, document_name, page_number.

    Returns
    -------
    (system_message, user_message) : tuple[str, str]
        Ready to be passed to the LLM as separate chat roles.
    """
    if not retrieved_chunks:
        # No context available – the system prompt will instruct the model to say so
        context_block = "No relevant passages were found in the knowledge base."
    else:
        passages = []
        for i, chunk in enumerate(retrieved_chunks, start=1):
            doc   = chunk.get("document_name", "Unknown Document")
            page  = chunk.get("page_number")
            text  = chunk.get("chunk_text", "").strip()
            label = f"[{i}] Source: {doc}" + (f", page {page}" if page else "")
            passages.append(f"{label}\n{text}")
        context_block = "\n\n".join(passages)

    user_message = (
        f"Context passages:\n"
        f"──────────────────────────────────\n"
        f"{context_block}\n"
        f"──────────────────────────────────\n\n"
        f"Question: {question}"
    )

    return SYSTEM_PROMPT, user_message
