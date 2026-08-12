# Architecture

```mermaid
flowchart LR
    TG[Telegram User] --> BOT[aiogram 3]
    BOT --> H[Handlers]
    H --> CASE[Case Manager]
    H --> DOC[Document Service]
    H --> RET[Retrieval Engine]
    RET --> DB[(SQLite)]
    H --> AI[AI Service]
    AI --> LLM[OpenAI-compatible LLM]
    H --> API[FastAPI Health]
```

The retrieval layer is intentionally implemented in Python using TF-IDF and cosine similarity.
That makes the core information-retrieval logic visible in the repository rather than hiding
everything behind a third-party vector database.
