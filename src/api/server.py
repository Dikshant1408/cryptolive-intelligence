"""
FastAPI Server - CryptoLive Intelligence
REST API for real-time RAG-based crypto intelligence
"""

import os
from typing import Optional, List

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from dotenv import load_dotenv

from src.rag.retriever import CryptoRAGRetriever
from src.utils.logger import setup_logger

# -------------------------------------------------
# Environment & Logger
# -------------------------------------------------
load_dotenv()
logger = setup_logger(__name__)

# -------------------------------------------------
# FastAPI App
# -------------------------------------------------
app = FastAPI(
    title="CryptoLive Intelligence API",
    description="Real-time RAG API for cryptocurrency market intelligence",
    version="1.0.0"
)

# -------------------------------------------------
# CORS
# -------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("CORS_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -------------------------------------------------
# Retriever (initialized on startup)
# -------------------------------------------------
retriever: Optional[CryptoRAGRetriever] = None


# -------------------------------------------------
# Pydantic Models
# -------------------------------------------------
class QueryRequest(BaseModel):
    question: str = Field(..., min_length=3, description="User question")
    top_k: int = Field(5, ge=1, le=10)
    time_filter: Optional[str] = Field(
        None, description="last_hour | last_day | last_week"
    )


class Source(BaseModel):
    title: str
    url: str
    source: str
    published_at: str
    relevance_score: float


class QueryResponse(BaseModel):
    answer: str
    sources: List[Source]
    last_updated: Optional[str]
    query: str
    num_sources: int


class HealthResponse(BaseModel):
    status: str
    version: str
    vector_store: str


# -------------------------------------------------
# Endpoints
# -------------------------------------------------
@app.get("/")
async def root():
    return {
        "service": "CryptoLive Intelligence API",
        "version": "1.0.0",
        "endpoints": ["/query", "/health", "/stats", "/docs"]
    }


@app.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        vector_store=os.getenv("VECTOR_STORE_URL", "http://localhost:8000")
    )


@app.post("/query", response_model=QueryResponse)
async def query_post(request: QueryRequest):
    if retriever is None:
        raise HTTPException(status_code=503, detail="Retriever not initialized")

    logger.info(f"Query received: {request.question}")

    try:
        result = await retriever.query(
            question=request.question,
            top_k=request.top_k,
            time_filter=request.time_filter
        )
        return result

    except Exception as exc:
        logger.exception("Query processing failed")
        raise HTTPException(status_code=500, detail="Query processing failed") from exc


@app.get("/query", response_model=QueryResponse)
async def query_get(
    q: str = Query(..., min_length=3),
    top_k: int = Query(5, ge=1, le=10),
    time_filter: Optional[str] = Query(None)
):
    request = QueryRequest(
        question=q,
        top_k=top_k,
        time_filter=time_filter
    )
    return await query_post(request)


@app.get("/stats")
async def get_stats():
    return {
        "status": "operational",
        "vector_store_connected": retriever is not None,
        "sources": ["NewsAPI", "GNews"],
        "note": "Stats endpoint not yet wired to vector store"
    }


# -------------------------------------------------
# Lifecycle Events
# -------------------------------------------------
@app.on_event("startup")
async def startup_event():
    global retriever

    logger.info("=" * 60)
    logger.info("Starting CryptoLive Intelligence API")

    retriever = CryptoRAGRetriever(
        vector_store_url=os.getenv("VECTOR_STORE_URL", "http://localhost:8000"),
        llm_model=os.getenv("LLM_MODEL", "gpt-4-turbo-preview"),
        temperature=float(os.getenv("LLM_TEMPERATURE", "0.7")),
        max_tokens=int(os.getenv("LLM_MAX_TOKENS", "1000"))
    )

    logger.info("Retriever initialized successfully")
    logger.info("=" * 60)


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Shutting down CryptoLive Intelligence API")


# -------------------------------------------------
# Local Dev Entry Point
# -------------------------------------------------
if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "server:app",
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", "8000")),
        reload=os.getenv("API_RELOAD", "true").lower() == "true",
        log_level="info"
    )
