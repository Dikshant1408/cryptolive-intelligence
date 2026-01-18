"""
CryptoLive Intelligence - Main Pathway Pipeline
Real-time RAG application for cryptocurrency news
"""

import os
from pathlib import Path

import pathway as pw
from dotenv import load_dotenv

from src.connectors.news_connector import NewsAPIConnector
from src.transformations.preprocessing import preprocess_articles
from src.transformations.deduplication import deduplicate_by_url
from src.rag.index_builder import build_vector_index
from src.utils.logger import setup_logger

# -------------------------------------------------
# Environment & Logging
# -------------------------------------------------
load_dotenv()
logger = setup_logger(__name__)

# -------------------------------------------------
# Constants
# -------------------------------------------------
CACHE_DIR = Path(os.getenv("PATHWAY_CACHE_DIR", "cache"))
PERSISTENCE_DIR = Path(os.getenv("PATHWAY_PERSISTENCE_DIR", "persistence"))

CACHE_DIR.mkdir(parents=True, exist_ok=True)
PERSISTENCE_DIR.mkdir(parents=True, exist_ok=True)
Path("logs").mkdir(exist_ok=True)


# -------------------------------------------------
# Pipeline
# -------------------------------------------------
def create_pipeline() -> None:
    """Create and run the Pathway pipeline"""

    logger.info("Initializing CryptoLive Intelligence Pipeline")

    # -------------------------------------------------
    # Schema
    # -------------------------------------------------
    class NewsArticle(pw.Schema):
        title: str
        content: str
        url: str
        published_at: str
        source: str

    # -------------------------------------------------
    # Data Ingestion
    # -------------------------------------------------
    logger.info("Setting up NewsAPI connector")

    news_connector = NewsAPIConnector(
        api_key=os.getenv("NEWS_API_KEY"),
        query=os.getenv(
            "NEWS_QUERY",
            "cryptocurrency OR bitcoin OR ethereum",
        ),
        interval=int(os.getenv("NEWS_POLL_INTERVAL", 60)),
        max_articles=int(os.getenv("NEWS_MAX_ARTICLES", 10)),
    )

    news_table = pw.io.python.read(
        news_connector,
        schema=NewsArticle,
        autocommit_duration_ms=1000,
    )

    logger.info("✓ News ingestion configured")

    # -------------------------------------------------
    # Transformations
    # -------------------------------------------------
    logger.info("Applying preprocessing and deduplication")

    processed = preprocess_articles(news_table)
    unique_articles = deduplicate_by_url(processed)

    # -------------------------------------------------
    # Vector Index (RAG)
    # -------------------------------------------------
    logger.info("Building vector index")

    vector_server = build_vector_index(
        unique_articles,
        embedding_model=os.getenv(
            "EMBEDDING_MODEL",
            "text-embedding-3-small",
        ),
        chunk_size=int(os.getenv("CHUNK_SIZE", 400)),
        cache_dir=str(CACHE_DIR),
        persistence_dir=str(PERSISTENCE_DIR),
    )

    logger.info("✓ Vector index ready (auto-updating)")

    # -------------------------------------------------
    # Serve Vector Store
    # -------------------------------------------------
    logger.info("Starting Pathway Vector Store server")

    vector_server.run_server(
        host=os.getenv("API_HOST", "0.0.0.0"),
        port=int(os.getenv("API_PORT", 8000)),
        with_cache=True,
        cache_backend=pw.persistence.Backend.filesystem(str(CACHE_DIR)),
        persistence_config=pw.persistence.Config.simple_config(
            pw.persistence.Backend.filesystem(str(PERSISTENCE_DIR)),
            snapshot_interval_ms=10_000,
        ),
    )


# -------------------------------------------------
# Entry Point
# -------------------------------------------------
def main() -> None:
    logger.info("=" * 60)
    logger.info("CryptoLive Intelligence – Real-Time RAG System")
    logger.info("=" * 60)
    logger.info(f"Query         : {os.getenv('NEWS_QUERY')}")
    logger.info(f"Poll Interval : {os.getenv('NEWS_POLL_INTERVAL', 60)}s")
    logger.info(f"Embedding     : {os.getenv('EMBEDDING_MODEL')}")
    logger.info(f"LLM Model     : {os.getenv('LLM_MODEL')}")
    logger.info("=" * 60)

    try:
        create_pipeline()
    except KeyboardInterrupt:
        logger.warning("Shutdown requested by user")
    except Exception as exc:
        logger.exception("Pipeline crashed")
        raise exc


if __name__ == "__main__":
    main()
