"""
Vector Index Builder
Creates and maintains an auto-updating vector index using Pathway LLM xPack
"""

import pathway as pw
from pathway.xpacks.llm import embedders, splitters, parsers
from pathway.xpacks.llm.vector_store import VectorStoreServer
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


# -------------------------------------------------
# Main Vector Index Builder
# -------------------------------------------------
def build_vector_index(
    articles_table: pw.Table,
    embedding_model: str = "text-embedding-3-small",
    chunk_size: int = 400,
) -> VectorStoreServer:
    """
    Build a real-time updating vector index for RAG.

    Args:
        articles_table: Pathway table with processed articles
        embedding_model: OpenAI embedding model name
        chunk_size: Maximum tokens per chunk

    Returns:
        Configured VectorStoreServer
    """

    logger.info("Building vector index with Pathway LLM xPack")
    logger.info("Embedding model: %s | Chunk size: %s", embedding_model, chunk_size)

    # -------------------------------------------------
    # Validate required columns
    # -------------------------------------------------
    required_columns = {"combined_text", "url", "published_at", "source", "title_clean"}
    missing = required_columns - set(articles_table.schema.keys())

    if missing:
        raise ValueError(f"Missing required columns in articles_table: {missing}")

    # -------------------------------------------------
    # Prepare documents
    # -------------------------------------------------
    documents = articles_table.select(
        text=pw.this.combined_text,
        metadata=pw.make_dict(
            url=pw.this.url,
            published_at=pw.this.published_at,
            source=pw.this.source,
            title=pw.this.title_clean,
        ),
    )

    logger.info("✓ Documents prepared")

    # -------------------------------------------------
    # Chunking
    # -------------------------------------------------
    splitter = splitters.TokenCountSplitter(
        max_tokens=chunk_size,
        encoding_name="cl100k_base",
    )

    chunks = documents.select(
        chunk=splitter(pw.this.text),
        metadata=pw.this.metadata,
    ).flatten(pw.this.chunk)

    logger.info("✓ Document chunking configured")

    # -------------------------------------------------
    # Embedder
    # -------------------------------------------------
    embedder = embedders.OpenAIEmbedder(
        model=embedding_model,
        retry_strategy=pw.asynchronous.FixedDelayRetryStrategy(
            max_retries=3,
            delay_ms=1000,
        ),
    )

    logger.info("✓ Embedder initialized")

    # -------------------------------------------------
    # Embedding pipeline
    # -------------------------------------------------
    embedded_chunks = chunks.select(
        text=pw.this.chunk,
        metadata=pw.this.metadata,
        embedding=embedder(pw.this.chunk),
    )

    logger.info("✓ Embedding pipeline ready")

    # -------------------------------------------------
    # Vector Store Server
    # -------------------------------------------------
    vector_store = VectorStoreServer(
        embedded_chunks,
        embedder=embedder,
        parser=parsers.ParseUnstructured(),
    )

    logger.info("✓ Vector store server created")
    logger.info("→ Index will auto-update as new articles arrive")

    return vector_store


# -------------------------------------------------
# Simple (Non-chunked) Index
# -------------------------------------------------
def create_simple_index(articles_table: pw.Table) -> pw.Table:
    """
    Create a simple vector index without chunking.
    Useful for small documents or testing.

    Args:
        articles_table: Input Pathway table

    Returns:
        Table with embeddings
    """

    embedder = embedders.OpenAIEmbedder(
        model="text-embedding-3-small"
    )

    indexed = articles_table.select(
        *pw.this,
        embedding=embedder(pw.this.combined_text),
    )

    logger.info("✓ Simple vector index created")

    return indexed


# -------------------------------------------------
# Hybrid Index (Placeholder)
# -------------------------------------------------
def build_hybrid_index(
    articles_table: pw.Table,
    use_bm25: bool = True,
) -> VectorStoreServer:
    """
    Build a hybrid index combining dense (vector) and sparse (BM25) retrieval.

    NOTE:
    Full BM25 support requires additional Pathway features.
    This currently falls back to dense vector indexing.

    Args:
        articles_table: Input table
        use_bm25: Whether to include BM25 scoring (future)

    Returns:
        VectorStoreServer
    """

    logger.warning("Hybrid index requested — falling back to dense vector index")
    return build_vector_index(articles_table)
