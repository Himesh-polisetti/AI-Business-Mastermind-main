# AI Business Mastermind

AI Business Mastermind is an AI-powered business assistant designed to help entrepreneurs discover business opportunities, evaluate ideas, and make informed business decisions.

## Current Features

- FastAPI backend foundation
- Modular project structure
- Environment-based configuration
- API health check
- Interactive API documentation

## Tech Stack

- Python
- FastAPI
- Uvicorn

## Getting Started

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Install the dependencies:

```powershell
pip install -r requirements.txt
```

Start the backend server:

```powershell
uvicorn backend.app.main:app --reload
```

## API Endpoints

| Endpoint | Description |
|---|---|
| `/api/v1/health` | Check application health |
| `/docs` | Interactive API documentation |

## Project Status

Under active development. Future enhancements include conversational AI, business knowledge retrieval, market research, financial analysis, and intelligent agent workflows.
