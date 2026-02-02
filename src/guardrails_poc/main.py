import os
from contextlib import asynccontextmanager

from dotenv import load_dotenv
from fastapi import FastAPI

from guardrails_poc.routers import chat

load_dotenv()
os.environ.setdefault("LANGCHAIN_TRACING_V2", "true")


@asynccontextmanager
async def lifespan(app: FastAPI):
    print(f"Starting Guardrails POC API | LangSmith: {os.getenv('LANGCHAIN_PROJECT', 'default')}")
    yield


app = FastAPI(
    title="Guardrails POC",
    description="LangGraph Guardrails with Native, LLM-based, and Guardrails.ai approaches",
    version="0.1.0",
    lifespan=lifespan,
)

app.include_router(chat.router)


@app.get("/health")
async def health():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
