# LexPilot AI — Telegram Legal Research Assistant

LexPilot AI is a portfolio-grade Telegram bot for legal professionals. It demonstrates how to combine conversational AI, document processing, retrieval, structured case workspaces, asynchronous Python, and a production-style API into one application.

> **Important:** This is a software demonstration, not a legal service. The bot must not be presented as a lawyer or as a substitute for qualified legal advice. AI output can be incomplete or wrong and should be verified against authoritative sources and the applicable jurisdiction.

## What it does

- **AI legal research assistant** — asks questions and returns structured answers.
- **Document analysis** — upload PDF/TXT documents and ask questions about them.
- **Retrieval-Augmented Generation (RAG)** — relevant document chunks are retrieved before an AI answer is generated.
- **Case workspaces** — create cases and keep their documents/context separated.
- **Legal issue spotting** — extracts potential issues, missing facts, risks, and follow-up questions.
- **Document summarization** — creates executive summaries with key facts and action items.
- **Conversation memory** — keeps recent case-specific context.
- **Citations** — answers based on retrieved document chunks and labels the source document/page when available.
- **FastAPI health endpoint** — useful for Docker/Railway/Render deployment.
- **SQLite persistence** — simple local development; can be switched to PostgreSQL later.
- **Dockerized** — ready for local container testing.

## Architecture

```text
Telegram
   │
   ▼
aiogram 3 ────────────────┐
   │                      │
   ▼                      ▼
Application Services    FastAPI /health
   │
   ├── Case Manager ─────── SQLite
   ├── Document Service ─── PDF/TXT extraction
   ├── Retrieval Engine ─── TF-IDF / cosine similarity
   └── AI Service ───────── OpenAI-compatible API
                              │
                              ▼
                       Structured legal response
```

## Project structure

```text
app/
├── bot.py                  # Telegram entry point
├── config.py               # Environment configuration
├── database.py             # SQLite schema and repository
├── models.py               # Pydantic/domain models
├── ai_service.py           # LLM integration
├── document_service.py     # PDF/TXT extraction and chunking
├── retrieval.py            # Lightweight local RAG engine
├── legal_prompts.py        # Legal-safe system prompts
├── handlers.py             # Telegram commands/messages
└── web.py                  # FastAPI health endpoint

data/                       # Local runtime data
.env.example
Dockerfile
docker-compose.yml
requirements.txt
README.md
```

## Commands

- `/start` — onboarding
- `/help` — command reference
- `/newcase <name>` — create a case workspace
- `/cases` — list your cases
- `/case <id>` — select a case
- `/ask <question>` — ask a legal research question
- `/summary` — summarize the selected case documents
- `/issues` — identify potential legal issues and missing facts
- `/clear` — clear recent conversation context

You can also upload a PDF or TXT file after selecting a case.

## Setup

### 1. Create environment

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\Activate.ps1
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure `.env`

Copy `.env.example` to `.env` and set:

```env
BOT_TOKEN=your_telegram_bot_token
OPENAI_API_KEY=your_api_key
OPENAI_MODEL=gpt-4.1-mini
```

The AI layer uses the OpenAI-compatible Responses API. The code is intentionally isolated in `ai_service.py`, so another provider can be substituted without changing the Telegram handlers.

### 4. Run

```bash
python -m app.bot
```

Health endpoint:

```bash
uvicorn app.web:app --host 0.0.0.0 --port 8000
```

For a single process, the bot starts the health server in the background.

## Docker

```bash
docker compose up --build
```

The container exposes port `8000` for `/health`.

## Security considerations

For a real legal product, add:

- PostgreSQL instead of SQLite
- encrypted document storage
- per-case authorization
- audit logs
- secret management
- malware/file-type scanning
- rate limiting
- data retention policies
- PII redaction
- provider-specific data processing controls
- jurisdiction-aware legal sources
- human review workflows
- automated tests and CI/CD

This repository intentionally demonstrates the engineering architecture without pretending that a prototype is production-grade legal infrastructure.

## Portfolio highlights

This project demonstrates:

- Python async programming
- Telegram Bot API / aiogram
- REST API with FastAPI
- database design
- document parsing
- text chunking
- information retrieval
- cosine similarity
- RAG architecture
- prompt engineering
- structured LLM output
- Docker
- environment-based configuration
- separation of concerns
- security-aware product design
