"""
Deduplication transformations
Ensures each unique article appears only once in the index
"""

import hashlib
import pathway as pw
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


# -------------------------------------------------
# Helpers
# -------------------------------------------------
def _validate_columns(table: pw.Table, required: set):
    missing = required - set(table.schema.keys())
    if missing:
        raise ValueError(f"Missing required columns: {missing}")


def hash_content(text: str) -> str:
    """
    Create a stable hash of content for deduplication.
    """
    if not text:
        return ""

    normalized = " ".join(text.lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


# -------------------------------------------------
# URL-based Deduplication
# -------------------------------------------------
def deduplicate_by_url(table: pw.Table) -> pw.Table:
    """
    Deduplicate articles by URL.
    Keeps the earliest article per URL based on timestamp.
    """

    logger.info("Configuring URL-based deduplication")

    _validate_columns(
        table,
        {
            "url",
            "title_clean",
            "content_clean",
            "source",
            "published_at",
            "combined_text",
            "timestamp",
        },
    )

    deduplicated = table.groupby(pw.this.url).reduce(
        url=pw.this.url,
        title_clean=pw.reducers.earliest(pw.this.title_clean, pw.this.timestamp),
        content_clean=pw.reducers.earliest(pw.this.content_clean, pw.this.timestamp),
        source=pw.reducers.earliest(pw.this.source, pw.this.timestamp),
        published_at=pw.reducers.earliest(pw.this.published_at, pw.this.timestamp),
        combined_text=pw.reducers.earliest(pw.this.combined_text, pw.this.timestamp),
        timestamp=pw.reducers.earliest(pw.this.timestamp, pw.this.timestamp),
    )

    logger.info("✓ URL deduplication ready")
    return deduplicated


# -------------------------------------------------
# Content-based Deduplication
# -------------------------------------------------
def deduplicate_by_content_hash(table: pw.Table) -> pw.Table:
    """
    Deduplicate articles by normalized content hash.
    More aggressive than URL-based deduplication.
    """

    logger.info("Configuring content-hash deduplication")

    _validate_columns(
        table,
        {
            "url",
            "title_clean",
            "content_clean",
            "source",
            "published_at",
            "combined_text",
            "timestamp",
        },
    )

    with_hash = table.select(
        *pw.this,
        content_hash=pw.apply(hash_content, pw.this.combined_text),
    )

    deduplicated = with_hash.groupby(pw.this.content_hash).reduce(
        url=pw.reducers.earliest(pw.this.url, pw.this.timestamp),
        title_clean=pw.reducers.earliest(pw.this.title_clean, pw.this.timestamp),
        content_clean=pw.reducers.earliest(pw.this.content_clean, pw.this.timestamp),
        source=pw.reducers.earliest(pw.this.source, pw.this.timestamp),
        published_at=pw.reducers.earliest(pw.this.published_at, pw.this.timestamp),
        combined_text=pw.reducers.earliest(pw.this.combined_text, pw.this.timestamp),
        timestamp=pw.reducers.earliest(pw.this.timestamp, pw.this.timestamp),
    )

    logger.info("✓ Content-hash deduplication ready")
    return deduplicated


# -------------------------------------------------
# Window-based Duplicate Detection (Placeholder)
# -------------------------------------------------
def detect_duplicates_within_window(
    table: pw.Table,
    window_duration_ms: int = 3_600_000,  # 1 hour
) -> pw.Table:
    """
    Detect duplicates within a time window.

    NOTE:
    Requires Pathway windowing primitives.
    Currently returns the input table unchanged.
    """

    logger.warning(
        "Window-based duplicate detection not yet implemented "
        "(window=%sms)",
        window_duration_ms,
    )

    return table
