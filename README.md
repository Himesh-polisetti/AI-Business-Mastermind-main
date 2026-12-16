# AI Business Mastermind

AI Business Mastermind is an AI-powered business intelligence assistant designed to help entrepreneurs discover business opportunities, evaluate ideas, research markets and make informed business decisions.

## Features

- Business opportunity discovery and idea validation
- Local AI inference using Ollama and Qwen models
- Retrieval-Augmented Generation (RAG) using Pinecone
- Live market research using Tavily
- Multi-agent orchestration using LangGraph
- Financial analysis and break-even calculations
- Business report analysis with PDF, TXT and Markdown uploads
- Persistent conversations and business memory using MySQL
- React-based business analysis workspace
- Evaluation and optional LangSmith tracing

## Tech Stack

| Component | Technology |
| --- | --- |
| Backend | Python, FastAPI |
| Frontend | React, Vite |
| Database | MySQL, SQLAlchemy |
| Vector database | Pinecone |
| LLM | Ollama, Qwen 3.5 |
| Embeddings | nomic-embed-text |
| Agent orchestration | LangGraph |
| Web research | Tavily |
| Evaluation | pytest, LangSmith |

## Architecture

```text
React frontend
    -> FastAPI backend
        -> LangGraph agent workflow
            -> Ollama (LLM inference)
            -> Pinecone (knowledge retrieval)
            -> Tavily (web research)
            -> Python (financial calculations)
        -> MySQL (conversations and business memory)
```

## Getting Started

### 1. Install backend dependencies

Requires Python 3.11+, Node.js 20+, MySQL and Ollama.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

Configure MySQL credentials, Pinecone settings and the Tavily API key in `.env`. Keep credentials out of version control.

### 2. Initialize the database

Start MySQL and execute `scripts/create_database.sql` using your MySQL client. Then run:

```powershell
python -m scripts.init_db
```

### 3. Configure Ollama

Start Ollama and download the configured models:

```powershell
ollama pull qwen3.5:4b-q4_K_M
ollama pull qwen3.5:2b-q4_K_M
ollama pull nomic-embed-text
```

### 4. Configure Pinecone

Create or reuse a dense vector index with 768 dimensions and cosine similarity. Set `PINECONE_API_KEY`, `PINECONE_INDEX` and `PINECONE_NAMESPACE` in `.env` to match your index.

To ingest the included starter business frameworks:

```powershell
python -m scripts.seed_knowledge
```

### 5. Run the backend

```powershell
uvicorn backend.app.main:app --host 127.0.0.1 --port 8000
```

API documentation: http://127.0.0.1:8000/docs

### 6. Run the frontend

In a separate terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Testing and Evaluation

```powershell
python -m pytest
python -m evaluations.run
```

Optional LangSmith tracing requires configuration and consent to send prompts and traces to an external service.

## Project Status

This project is a local development prototype. It uses a shared operator access key rather than full user authentication. Do not expose it publicly without appropriate authentication, authorization and security controls. Report analysis is limited to extracted text excerpts and does not support OCR. AI-generated business recommendations require independent verification and do not guarantee profitability.
