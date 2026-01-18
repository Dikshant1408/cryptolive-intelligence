"""
Preprocessing transformations for news articles
Cleans, normalizes, and enriches incoming data
"""

import re
from datetime import datetime, timezone
from urllib.parse import urlparse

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


# -------------------------------------------------
# Text Cleaning
# -------------------------------------------------
def clean_text(text: str) -> str:
    """Clean and normalize text content."""
    if not text:
        return ""

    text = re.sub(r"<[^>]+>", " ", text)                 # remove HTML
    text = re.sub(r"http\S+|www\.\S+", " ", text)        # remove URLs
    text = re.sub(r"[^\w\s.,!?-]", " ", text)            # keep punctuation
    text = re.sub(r"\s+", " ", text)                     # normalize spaces

    return text.strip()


def combine_text(title: str, content: str, source: str) -> str:
    return (
        f"Title: {clean_text(title)}\n\n"
        f"Content: {clean_text(content)}\n\n"
        f"Source: {source}"
    )


# -------------------------------------------------
# Timestamp Handling
# -------------------------------------------------
def parse_timestamp(value: str) -> int:
    """Parse ISO timestamp to Unix milliseconds (UTC)."""
    try:
        dt = datetime.fromisoformat(value.replace("Z", "+00:00"))
        return int(dt.timestamp() * 1000)
    except Exception:
        return int(datetime.now(timezone.utc).timestamp() * 1000)


def ingestion_timestamp(_: str) -> int:
    """Generate ingestion timestamp (ms)."""
    return int(datetime.now(timezone.utc).timestamp() * 1000)


# -------------------------------------------------
# URL Helpers
# -------------------------------------------------
def extract_domain(url: str) -> str:
    try:
        return urlparse(url).netloc or "unknown"
    except Exception:
        return "unknown"


# -------------------------------------------------
# Main Preprocessing
# -------------------------------------------------
def preprocess_articles(news_table: pw.Table) -> pw.Table:
    """
    Apply preprocessing transformations to news articles.
    """

    logger.info("Configuring preprocessing transformations")

    _validate_columns(
        news_table,
        {"title", "content", "url", "published_at", "source"},
    )

    processed = news_table.select(
        title_clean=pw.apply(clean_text, pw.this.title),
        content_clean=pw.apply(clean_text, pw.this.content),
        url=pw.this.url,
        published_at=pw.this.published_at,
        source=pw.this.source,
        combined_text=pw.apply(
            combine_text,
            pw.this.title,
            pw.this.content,
            pw.this.source,
        ),
        timestamp=pw.apply(parse_timestamp, pw.this.published_at),
    )

    logger.info("✓ Text preprocessing configured")
    return processed


# -------------------------------------------------
# Metadata Enrichment
# -------------------------------------------------
def add_metadata(table: pw.Table) -> pw.Table:
    """
    Add metadata fields used downstream.
    """

    _validate_columns(table, {"content_clean", "url"})

    enriched = table.select(
        *pw.this,
        ingested_at=pw.apply(ingestion_timestamp, pw.this.url),
        content_length=pw.apply(len, pw.this.content_clean),
        domain=pw.apply(extract_domain, pw.this.url),
    )

    logger.info("✓ Metadata enrichment configured")
    return enriched


# -------------------------------------------------
# Quality Filtering
# -------------------------------------------------
def filter_quality_articles(
    table: pw.Table,
    min_length: int = 50,
) -> pw.Table:
    """
    Filter out low-quality or empty articles.
    """

    _validate_columns(table, {"content_length"})

    filtered = table.filter(pw.this.content_length >= min_length)

    logger.info("✓ Quality filtering applied (min_length=%s)", min_length)
    return filtered
