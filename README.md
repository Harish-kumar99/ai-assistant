# Local AI Assistant

A local, privacy-first AI assistant built with Python, Streamlit, Ollama, ChromaDB, and SQLite. It supports both general conversational chat and Retrieval-Augmented Generation (RAG) for answering questions from local PDF documents.

## Features

- **Normal Chat**: Streamed conversational responses from a local Ollama LLM (`gemma3:1b`) with a configurable system prompt.
- **Document Q&A (RAG)**: Semantic search over ingested PDF documents using local embeddings (`nomic-embed-text`) and ChromaDB, answering strictly from retrieved document sections with follow-up question context.
- **Persistent Conversation History**: Conversations and messages are stored locally in SQLite (`chatbot.db`) and accessible from the Streamlit sidebar.
- **Modular Architecture**: Separate modules for PDF extraction, heading-aware text chunking, embedding generation, vector storage, database persistence, and logging.

## Tech Stack

- **UI**: [Streamlit](https://streamlit.io/)
- **LLM & Embeddings**: [Ollama](https://ollama.com/) (`gemma3:1b` for chat, `nomic-embed-text` for embeddings)
- **Vector Store**: [ChromaDB](https://www.trychroma.com/) (persisted in `./chroma_db`)
- **PDF Parsing**: [PyMuPDF](https://pymupdf.readthedocs.io/) (`pymupdf`)
- **Database**: SQLite (`sqlite3`, persisted in `chatbot.db`)

## Project Structure

```text
local-ai-assistant/
├── app.py                          # Streamlit web application
├── main.py                         # CLI entry point
├── sample.pdf                      # Sample PDF for Document Q&A
└── chatbot/
    ├── config.py                   # Model, RAG thresholds, and system prompt settings
    ├── conversation.py             # CLI chat loop and commands
    ├── conversation_manager.py     # Conversation state & message persistence helpers
    ├── database.py                 # SQLite schema and CRUD operations
    ├── document_ingestion.py       # PDF ingestion pipeline (extract -> chunk -> embed -> store)
    ├── embedding.py                # Ollama embedding generation (nomic-embed-text)
    ├── logger.py                   # File (chatbot.log) and console logging setup
    ├── ollama_client.py            # Streaming Ollama chat client
    ├── pdf_reader.py               # PDF text extraction via PyMuPDF
    ├── rag.py                      # RAG retrieval and grounded response generation
    ├── text_chunker.py             # Heading-aware sentence chunker
    └── vector_store.py             # ChromaDB persistent client and similarity search
```

## Prerequisites

1. **Python 3.12+**
2. **[Ollama](https://ollama.com/)** installed and running locally.
3. Pull the required Ollama models:

```bash
ollama pull gemma3:1b
ollama pull nomic-embed-text
```

## Setup & Installation

1. Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install the required packages:

```bash
pip install streamlit ollama chromadb pymupdf
```

## Usage

### 1. Ingest a PDF Document (for Document Q&A)

Before querying documents in Document Q&A mode, ingest `sample.pdf` into the local ChromaDB vector store:

```bash
python -m chatbot.document_ingestion
```

To ingest a different PDF, call `ingest_pdf("path/to/your.pdf")` from `chatbot.document_ingestion`.

### 2. Run the Web Interface

Start the Streamlit app:

```bash
streamlit run app.py
```

In the web UI, you can:
- Switch between **Normal Chat** and **Document Q&A** modes.
- Click **＋ New Chat** to start a new conversation.
- Reopen saved conversations from the **Conversations** sidebar.

## Configuration

Settings in [`chatbot/config.py`](chatbot/config.py):

| Setting | Default | Description |
| --- | --- | --- |
| `MODEL_NAME` | `"gemma3:1b"` | Ollama chat model |
| `TEMPERATURE` | `0.7` | Sampling temperature |
| `RAG_DISTANCE_THRESHOLD` | `0.9` | Max vector distance allowed for a RAG match |
| `RAG_RETRIEVAL_LIMIT` | `5` | Number of chunks retrieved per query |
| `SYSTEM_PROMPT` | *(defined in file)* | Default assistant behavior instructions |

## Generated Local Files

Running the application creates local state files (ignored by `.gitignore`):
- `chatbot.db` — SQLite database storing conversations and messages
- `chroma_db/` — Persistent ChromaDB vector store
- `chatbot.log` — Application logs
