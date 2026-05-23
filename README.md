# Internal AI Knowledge Platform

A backend-first Retrieval-Augmented Generation (RAG) platform built with FastAPI, Supabase (PostgreSQL + pgvector), and SentenceTransformers. It provides document and code ingestion, semantic chunking, vector embeddings, and semantic search over documents and codebases.

This repository was developed as a Python Developer system-design and implementation assignment.

---

## Tech stack

| Layer | Technology |
|---|---|
| API framework | FastAPI |
| Database | Supabase (PostgreSQL) |
| Vector storage | pgvector |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Embeddings | sentence-transformers |
| OCR | Tesseract OCR |
| PDF parsing | PyMuPDF |
| Async processing | FastAPI BackgroundTasks |

---

## Features

- Ingest PDFs (with OCR fallback for scanned PDFs)
- Ingest code and text files (`.py`, `.md`, `.txt`)
- Semantic chunking and token-aware splitting
- Generate and store vector embeddings
- Semantic search over documents and codebases

### Processing pipeline

1. Upload file
2. Extract text (or OCR for scanned PDFs)
3. Chunk text
4. Generate embeddings
5. Store vectors in pgvector

---

## Semantic search

Natural-language search across documents and code files using SentenceTransformer embeddings and pgvector cosine-similarity queries.

Example queries:

```
What is AI orchestration?
proxy rotation
retry failed requests
```

---

## System architecture

High-level components:

- FastAPI (API layer and orchestration)
- Parser service (text extraction and OCR fallback)
- Chunking utility (token-aware splitting)
- Embedding service (SentenceTransformers)
- Supabase PostgreSQL with pgvector (vector storage and retrieval)

---

## Project structure

```
app/
├── api/
│   ├── routes/
│   └── router.py
├── core/
│   └── config.py
├── db/
│   ├── base.py
│   ├── models.py
│   ├── session.py
│   └── init_db.py
├── services/
│   ├── parser_service.py
│   ├── embedding_service.py
│   ├── ingestion_service.py
│   └── retrieval_service.py
├── utils/
│   └── chunking.py
└── main.py
```

---

## Setup

1. Clone the repository

```bash
git clone <repo-url>
cd internal-ai-kb
```

2. Create and activate a virtual environment

Windows:

```powershell
python -m venv venv
venv\\Scripts\\Activate.ps1
```

Linux / macOS:

```bash
python -m venv venv
source venv/bin/activate
```

3. Install dependencies

```bash
pip install -r requirements.txt
```

---

## Environment variables

Create a `.env` file with the following variables (example values):

```
DATABASE_URL=postgresql://postgres:password@host:5432/postgres
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your_supabase_key
GEMINI_API_KEY=your_gemini_key
TESSERACT_CMD=C:\\\\Program Files\\\\Tesseract-OCR\\\\tesseract.exe
```

---

## Supabase setup

1. Create a Supabase project.
2. Enable the `vector` (pgvector) extension in the SQL editor:

```sql
create extension if not exists vector;
```

3. Copy the database URL and API keys from the Supabase dashboard and add them to `.env`.

---

## Database migrations

```bash
alembic upgrade head
```

---

## Run the server

```bash
uvicorn app.main:app --reload
```

Swagger UI: http://127.0.0.1:8000/docs

---

## API endpoints

- `POST /documents` — Uploads and processes files asynchronously.
- `GET /documents/{document_id}/preview` — Preview parsed text for a document.
- `GET /documents/{document_id}/chunks` — Preview stored chunks for a document.
- `GET /search` — Semantic search (query params: `query`, `limit`, `file_type`).
- `DELETE /documents/{document_id}` — Soft-delete document metadata and remove vector chunks.
- `GET /health` — Health check endpoint.

---

## Database schema (summary)

`documents` — Stores uploaded file metadata:

| Column | Type |
|---|---|
| id | UUID |
| filename | TEXT |
| file_type | TEXT |
| status | TEXT |
| created_at | TIMESTAMP |
| deleted_at | TIMESTAMP |

`document_chunks` — Stores chunked content and embeddings:

| Column | Type |
|---|---|
| id | UUID |
| document_id | UUID |
| chunk_index | INTEGER |
| content | TEXT |
| embedding | VECTOR |
| token_count | INTEGER |

`query_logs` — Stores query analytics and usage data.

| id | UUID |
| query | TEXT |
| latency_ms | INTEGER |
| results_count | INTEGER |

---

# Design Decisions

## Why pgvector?

- native PostgreSQL extension
- easy Supabase integration
- production friendly
- avoids external vector DB complexity

---

## Why BackgroundTasks Instead of Celery?

Assignment scope is relatively small.

FastAPI BackgroundTasks provided:

- simple async ingestion
- non-blocking uploads
- lower operational complexity

For larger scale systems:
Celery + Redis/RabbitMQ would be preferred.

---

## OCR Fallback Strategy

Some PDFs contained scanned/image-based content.

Pipeline:

```text
Try Native PDF Extraction
        ↓
Fallback to OCR using Tesseract
```

This improved robustness significantly for real-world documents.

---

# Scaling Strategy

For ~100 concurrent internal users:

Current architecture is sufficient.

Potential production improvements:

- move ingestion to Celery workers
- use Redis queue
- add chunk caching
- add reranking layer
- hybrid BM25 + vector search
- distributed embedding workers

---

# Tradeoffs

| Decision | Tradeoff |
|---|---|
| BackgroundTasks | simpler but limited scalability |
| local embeddings | easier deployment but slower than hosted APIs |
| OCR fallback | more reliable but slower ingestion |
| chunk overlap | better retrieval but more storage |

---

# Future Improvements

- Hybrid search
- LLM answer generation
- Authentication
- Multi-tenant support
- Streaming responses
- Reranking
- Better OCR preprocessing

---

# Assignment Validation

Successfully demonstrated:

- PDF semantic retrieval
- Codebase semantic retrieval
- OCR fallback ingestion
- Vector search using pgvector
- Semantic chunk retrieval

---

# Proof Of Execution

Screenshots demonstrating:

- PDF ingestion
- OCR extraction
- code file ingestion
- semantic search
- vector storage
- API functionality

are available inside:

```text
submission_screenshots/
```

# Author

Aditya Dave
