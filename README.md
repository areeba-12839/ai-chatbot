# MindVista — Smart AI Support Assistant

A full-stack, context-aware AI chatbot that answers questions **strictly** from user-provided content. Built with a RAG (Retrieval-Augmented Generation) pipeline to eliminate hallucination.

---

## Project Overview

MindVista lets users:

1. **Ingest** custom content (paste text or upload a `.txt` file)
2. **Ask** questions against that content
3. **Receive** accurate, source-grounded answers — no hallucination

If the answer isn't in the content, the system responds:
> "I don't have enough information to answer that."

---

## Tech Stack

| Layer     | Technology                              |
| --------- | --------------------------------------- |
| Frontend  | Next.js 16, TypeScript, Tailwind CSS v4 |
| Backend   | Python 3.11+, FastAPI                   |
| AI/ML     | OpenAI API, FAISS vector store          |
| Embedding | `text-embedding-3-small`                |
| LLM       | `gpt-4o-mini`                           |

---

## Architecture

```
┌─────────────────────┐        ┌──────────────────────────────┐
│   Next.js Frontend  │  HTTP  │       FastAPI Backend         │
│                     │◄──────►│                              │
│  • Knowledge Page   │        │  POST /ingest                │
│  • Chat Page        │        │    → chunk text              │
│                     │        │    → embed chunks (OpenAI)   │
└─────────────────────┘        │    → store in FAISS          │
                               │                              │
                               │  POST /ask                   │
                               │    → embed question          │
                               │    → retrieve top-K chunks   │
                               │    → send to LLM as context  │
                               │    → stream answer back      │
                               └──────────────────────────────┘
```

---

## How RAG Works

1. **Chunking** — Input text is split into overlapping word-level chunks (default 500 words, 50-word overlap).
2. **Embedding** — Each chunk is embedded using OpenAI's `text-embedding-3-small` model.
3. **Indexing** — Embeddings are stored in an in-memory FAISS index with inner-product similarity.
4. **Retrieval** — On each question, the query is embedded and the top-K most similar chunks are retrieved.
5. **Generation** — Retrieved chunks are sent as context to `gpt-4o-mini` with a strict system prompt that forbids hallucination.
6. **Streaming** — The LLM response is streamed token-by-token to the frontend for a live typing effect.

---

## Setup

### Prerequisites

- Python 3.11+
- Node.js 18+
- An OpenAI API key

### 1. Clone the repo

```bash
git clone <repo-url>
cd mindvista
```

### 2. Backend

```bash
cd backend
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env from example
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run the server
uvicorn main:app --reload --port 8000
```

### 3. Frontend

```bash
cd frontend
npm install

# Create .env.local from example
cp .env.local.example .env.local

# Run the dev server
npm run dev
```

Open [http://localhost:3000](http://localhost:3000) in your browser.

---

## Environment Variables

### Backend (`backend/.env`)

| Variable          | Description                  | Default                   |
| ----------------- | ---------------------------- | ------------------------- |
| `OPENAI_API_KEY`  | Your OpenAI API key          | *(required)*              |
| `CHUNK_SIZE`      | Words per chunk              | `500`                     |
| `CHUNK_OVERLAP`   | Overlap between chunks       | `50`                      |
| `TOP_K`           | Chunks retrieved per query   | `3`                       |
| `EMBEDDING_MODEL` | OpenAI embedding model       | `text-embedding-3-small`  |
| `LLM_MODEL`      | OpenAI chat model            | `gpt-4o-mini`             |

### Frontend (`frontend/.env.local`)

| Variable               | Description           | Default                  |
| ---------------------- | --------------------- | ------------------------ |
| `NEXT_PUBLIC_API_URL`  | Backend API base URL  | `http://localhost:8000`  |

---

## API Endpoints

### `POST /ingest`

Ingest content for the knowledge base.

- **Body** (form-data): `text` (string) OR `file` (.txt upload)
- **Response**: `{ message, chunks_created }`

### `POST /ask`

Ask a question against ingested content.

- **Body** (JSON): `{ question: string, stream?: boolean }`
- **Response**: `{ answer, sources }` or streamed text

### `GET /health`

Health check endpoint.

---

## Assumptions

- Single-user, single-session: the in-memory vector store is shared across the process and resets on new ingestion.
- Only `.txt` files are supported for upload.
- The OpenAI API is used for both embeddings and generation.
- Content must be ingested before questions can be asked.

---

## Future Improvements

- Multi-file and PDF/DOCX support
- Persistent vector store (e.g., Chroma, Pinecone)
- User authentication and session management
- Chat history persistence (database-backed)
- LangChain/LlamaIndex integration for advanced retrieval
- Multi-turn conversation memory with context window management
- Source highlighting in the chat UI
- Deployment automation (Docker, Vercel + Render)

---

## Loom Video Script

### 1. Architecture (30s)
"MindVista is a two-part system: a Next.js frontend and a FastAPI backend. The frontend has two pages — one for uploading content, one for chatting. The backend implements a RAG pipeline using FAISS for vector search and OpenAI for embeddings and generation."

### 2. AI Logic (30s)
"When content is ingested, it's split into overlapping chunks, embedded, and stored in FAISS. When a user asks a question, we embed the query, retrieve the top 3 most relevant chunks, and send them as context to GPT-4o-mini with a strict system prompt. If the answer isn't in the context, the model is instructed to say so."

### 3. Demo Walkthrough (60s)
"Let me paste some content... click Process... now switch to Chat and ask a question. You can see the answer streaming in real-time. If I ask something unrelated, the system correctly says it doesn't have enough information."

### 4. Limitations (20s)
"Current limitations: single-user in-memory store, .txt files only, and no persistent chat history. These are intentional trade-offs for simplicity — all solvable with the improvements listed in the README."

---

## Project Structure

```
mindvista/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── routes/
│   │   ├── ingest.py        # POST /ingest endpoint
│   │   └── ask.py           # POST /ask endpoint
│   ├── services/
│   │   ├── ingest_service.py
│   │   └── ask_service.py
│   ├── ai/
│   │   ├── config.py        # Environment config
│   │   ├── chunker.py       # Text chunking logic
│   │   ├── embeddings.py    # OpenAI embedding generation
│   │   ├── vector_store.py  # FAISS vector store
│   │   └── llm.py           # LLM prompt + generation
│   ├── utils/
│   │   └── file_parser.py   # File upload parsing
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── app/
│   │   ├── layout.tsx       # Root layout with navbar
│   │   ├── page.tsx         # Knowledge Input page
│   │   ├── chat/page.tsx    # Chat Interface page
│   │   └── globals.css      # Tailwind + custom styles
│   ├── components/
│   │   └── Navbar.tsx       # Navigation bar
│   ├── hooks/
│   │   ├── useIngest.ts     # Ingestion state hook
│   │   └── useChat.ts       # Chat state + streaming hook
│   ├── services/
│   │   └── api.ts           # API client functions
│   └── .env.local.example
└── README.md
```
