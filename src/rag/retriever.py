"""
RAG Retriever - Query processing and document retrieval
"""

import os
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from datetime import datetime, timezone

from openai import OpenAI
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


# =================================================
# Data Models
# =================================================
@dataclass(frozen=True)
class RetrievedDocument:
    text: str
    url: str
    published_at: str
    source: str
    title: str
    score: float


# =================================================
# Retriever
# =================================================
class CryptoRAGRetriever:
    """
    RAG retriever for cryptocurrency news.
    Handles retrieval, context construction, and answer generation.
    """

    def __init__(
        self,
        vector_store_url: str = "http://localhost:8000",
        llm_model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 1000,
        api_key: Optional[str] = None,
    ):
        self.vector_store_url = vector_store_url
        self.llm_model = llm_model or os.getenv("LLM_MODEL", "gpt-4.1-mini")
        self.temperature = temperature
        self.max_tokens = max_tokens

        self.client = OpenAI(
            api_key=api_key or os.getenv("OPENAI_API_KEY")
        )

        logger.info(
            "CryptoRAGRetriever initialized | model=%s | vector_store=%s",
            self.llm_model,
            self.vector_store_url,
        )

    # -------------------------------------------------
    # Public API
    # -------------------------------------------------
    async def query(
        self,
        question: str,
        top_k: int = 5,
        time_filter: Optional[str] = None,
    ) -> Dict[str, Any]:
        logger.info("Processing query: %s", question)

        documents = await self._retrieve_documents(question, top_k, time_filter)

        if not documents:
            return {
                "answer": (
                    "I don't have enough indexed information yet to answer this question. "
                    "The knowledge base may still be updating."
                ),
                "sources": [],
                "last_updated": None,
                "query": question,
                "num_sources": 0,
            }

        context = self._build_context(documents)
        answer = await self._generate_answer(question, context, documents)

        return {
            "answer": answer,
            "sources": [
                {
                    "title": d.title,
                    "url": d.url,
                    "source": d.source,
                    "published_at": d.published_at,
                    "relevance_score": d.score,
                }
                for d in documents
            ],
            "last_updated": documents[0].published_at,
            "query": question,
            "num_sources": len(documents),
        }

    # -------------------------------------------------
    # Retrieval (Stub)
    # -------------------------------------------------
    async def _retrieve_documents(
        self,
        query: str,
        top_k: int,
        time_filter: Optional[str],
    ) -> List[RetrievedDocument]:
        """
        Retrieve documents from vector store.

        NOTE:
        This is intentionally left as a stub.
        Wire this to Pathway VectorStoreServer `/search` endpoint.
        """

        logger.warning("Vector retrieval not yet implemented")
        return []

    # -------------------------------------------------
    # Context Construction
    # -------------------------------------------------
    def _build_context(self, docs: List[RetrievedDocument]) -> str:
        blocks = []

        for i, doc in enumerate(docs, start=1):
            blocks.append(
                f"[Source {i}]\n"
                f"Title: {doc.title}\n"
                f"Source: {doc.source}\n"
                f"Published: {doc.published_at}\n"
                f"Content: {doc.text}\n"
                f"URL: {doc.url}"
            )

        return "\n\n---\n\n".join(blocks)

    # -------------------------------------------------
    # LLM Answer Generation
    # -------------------------------------------------
    async def _generate_answer(
        self,
        question: str,
        context: str,
        docs: List[RetrievedDocument],
    ) -> str:
        system_prompt = (
            "You are CryptoLive Intelligence, an expert cryptocurrency analyst.\n"
            "Rules:\n"
            "- Use ONLY the provided sources\n"
            "- Do NOT speculate or hallucinate\n"
            "- Emphasize recency when relevant\n"
            "- If uncertain, state uncertainty clearly"
        )

        user_prompt = (
            f"Question:\n{question}\n\n"
            f"Sources:\n{context}\n\n"
            "Answer:"
        )

        try:
            response = self.client.chat.completions.create(
                model=self.llm_model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                temperature=self.temperature,
                max_tokens=self.max_tokens,
            )

            answer = response.choices[0].message.content.strip()

            if docs and self._is_very_recent(docs[0].published_at):
                answer = f"🔴 BREAKING / RECENT:\n{answer}"

            return answer

        except Exception as exc:
            logger.exception("LLM generation failed")
            return "An error occurred while generating the answer."

    # -------------------------------------------------
    # Helpers
    # -------------------------------------------------
    @staticmethod
    def _is_very_recent(timestamp: str, hours: int = 2) -> bool:
        try:
            published = datetime.fromisoformat(
                timestamp.replace("Z", "+00:00")
            ).astimezone(timezone.utc)

            now = datetime.now(timezone.utc)
            return (now - published).total_seconds() < hours * 3600

        except Exception:
            return False
