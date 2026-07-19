# 📚 Local RAG AI Assistant with Microsoft Foundry Local

A fully **offline** document Q&A chatbot built with Python, SQLite, and Microsoft Foundry Local.  
Upload your own documents, ask questions about them, and receive answers grounded in your content — no internet connection required.

---

## How It Works

This project implements the **RAG (Retrieval-Augmented Generation)** pattern:

```
┌────────────────────────────────────────────────────────────┐
│                     RAG Pipeline                           │
│                                                            │
│  1. LOAD       Read PDF / TXT / DOCX files                 │
│       ↓                                                    │
│  2. CHUNK      Split text into overlapping passages        │
│       ↓                                                    │
│  3. EMBED      Convert each chunk → vector (Foundry Local) │
│       ↓                                                    │
│  4. STORE      Save chunks + vectors in SQLite             │
│       ↓   (indexing done once; steps 5-7 run per question) │
│  5. RETRIEVE   Embed the question, find top-K similar      │
│       ↓        chunks via cosine similarity                │
│  6. PROMPT     Build a prompt: system rules + context      │
│       ↓        passages + user question                    │
│  7. GENERATE   Local LLM (Foundry Local) produces answer   │
└────────────────────────────────────────────────────────────┘
```

### Why RAG?
* **Reduces hallucination** – the model only uses *your* documents.  
* **Source citations** – answers reference the document and page number.  
* **Fully offline** – Foundry Local runs models on-device with no cloud calls.

---

## Project Structure

```
project/
│
├── main.py            ← entry point  (streamlit run main.py)
├── config.py          ← all settings (paths, model names, chunk size …)
├── database.py        ← SQLite helpers (create, insert, fetch, delete)
├── document_loader.py ← load PDF / TXT / DOCX files
├── chunking.py        ← split text into overlapping chunks
├── embedding.py       ← generate embeddings + cosine similarity
├── retrieval.py       ← vector search over the SQLite database
├── prompt_builder.py  ← build the final LLM prompt
├── llm.py             ← call Foundry Local (or placeholder)
├── ui.py              ← Streamlit interface
├── utils.py           ← shared helper functions
├── requirements.txt
│
├── documents/         ← drop your files here
└── data/
    └── rag_database.db
```

---

## Quick-Start Guide

### 1. Clone / download the project

```bash
git clone <your-repo-url>
cd project
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS / Linux
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. (Optional) Install Microsoft Foundry Local

Follow the official guide:  
<https://learn.microsoft.com/en-us/azure/ai-foundry/foundry-local/get-started>

```bash
pip install foundry-local-sdk openai
```

Then download the models:

```bash
# embedding model
foundry model run qwen3-embedding-0.6b
# chat model
foundry model run phi-3.5-mini
```

> **Without Foundry Local** the app runs in *placeholder mode*: retrieval works fully, but the LLM step returns an informative message instead of a real answer.

### 5. Run the app

```bash
streamlit run main.py
```

Your browser will open at `http://localhost:8501`.

---

## Using the App

1. **Upload documents** using the sidebar file uploader (PDF, TXT, or DOCX).  
2. Click **Save Uploaded Files** to copy them to the `documents/` folder.  
3. Click **Process Documents** to chunk, embed, and index them.  
4. Type your question in the main panel and click **Ask**.  
5. Read the answer and expand **View Retrieved Passages** to see exactly which text was used.

---

## Configuration

All tuneable values live in `config.py`:

| Setting | Default | Description |
|---|---|---|
| `CHUNK_SIZE` | 500 | Characters per chunk |
| `CHUNK_OVERLAP` | 50 | Characters shared between chunks |
| `TOP_K` | 4 | Passages retrieved per query |
| `EMBEDDING_MODEL` | `qwen3-embedding-0.6b` | Foundry Local embedding model alias |
| `LLM_MODEL` | `phi-3.5-mini` | Foundry Local chat model alias |

---

## Key Technologies

| Technology | Role |
|---|---|
| [Microsoft Foundry Local](https://learn.microsoft.com/azure/ai-foundry/foundry-local/) | On-device LLM & embedding inference |
| SQLite (`sqlite3`) | Lightweight local vector store |
| Streamlit | Web UI |
| pypdf | PDF text extraction |
| python-docx | DOCX text extraction |

---

## Licence

MIT – free to use, modify, and distribute.
