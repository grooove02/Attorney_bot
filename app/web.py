from fastapi import FastAPI
from .database import init_db

app = FastAPI(title="LexPilot AI", version="1.0.0")


@app.on_event("startup")
async def startup():
    await init_db()


@app.get("/health")
async def health():
    return {"status": "ok", "service": "lexpilot-ai"}
