"""
News Connectors for Pathway
- NewsAPI.org
- GNews.io

Polls external APIs and streams deduplicated articles
"""

import time
import requests
from datetime import datetime, timedelta
from typing import Set
import pathway as pw
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# -------------------------------------------------
# Shared Helpers
# -------------------------------------------------
MAX_SEEN_URLS = 5_000  # prevent memory leaks
REQUEST_TIMEOUT = 10


def normalize_timestamp(value: str) -> str:
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
    except Exception:
        return datetime.utcnow().isoformat()


# -------------------------------------------------
# Base News Connector
# -------------------------------------------------
class BaseNewsConnector(pw.io.python.ConnectorSubject):
    def __init__(self, interval: int):
        super().__init__()
        self.interval = interval
        self.seen_urls: Set[str] = set()

    def _deduplicate(self, url: str) -> bool:
        if not url or url in self.seen_urls:
            return False

        self.seen_urls.add(url)
        if len(self.seen_urls) > MAX_SEEN_URLS:
            self.seen_urls.pop()
        return True

    def _sleep(self):
        time.sleep(self.interval)


# -------------------------------------------------
# NewsAPI Connector
# -------------------------------------------------
class NewsAPIConnector(BaseNewsConnector):
    """
    Pathway connector for NewsAPI.org
    """

    def __init__(
        self,
        api_key: str,
        query: str = "cryptocurrency",
        interval: int = 60,
        max_articles: int = 10,
    ):
        super().__init__(interval)
        self.api_key = api_key
        self.query = query
        self.max_articles = max_articles
        self.base_url = "https://newsapi.org/v2/everything"

        logger.info("NewsAPI Connector initialized | query='%s'", query)

    def run(self):
        iteration = 0

        while True:
            iteration += 1
            logger.info("NewsAPI poll #%s", iteration)

            try:
                from_time = (datetime.utcnow() - timedelta(hours=2)).isoformat()

                response = requests.get(
                    self.base_url,
                    params={
                        "q": self.query,
                        "apiKey": self.api_key,
                        "sortBy": "publishedAt",
                        "language": "en",
                        "from": from_time,
                        "pageSize": self.max_articles,
                    },
                    timeout=REQUEST_TIMEOUT,
                )

                response.raise_for_status()
                data = response.json()

                if data.get("status") != "ok":
                    logger.warning("NewsAPI returned non-ok status")
                    self._sleep()
                    continue

                articles = data.get("articles", [])
                new_count = 0

                for article in articles:
                    url = article.get("url")
                    if not self._deduplicate(url):
                        continue

                    if not article.get("title") or not article.get("description"):
                        continue

                    new_count += 1

                    self.next(
                        title=article["title"],
                        content=article["description"],
                        url=url,
                        published_at=normalize_timestamp(article.get("publishedAt", "")),
                        source=article.get("source", {}).get("name", "NewsAPI"),
                    )

                logger.info("✓ %s articles (%s new)", len(articles), new_count)

            except requests.exceptions.RequestException as exc:
                logger.error("NewsAPI request failed: %s", exc)
            except Exception:
                logger.exception("Unexpected NewsAPI error")

            self._sleep()


# -------------------------------------------------
# GNews Connector
# -------------------------------------------------
class GNewsConnector(BaseNewsConnector):
    """
    Pathway connector for GNews.io
    """

    def __init__(
        self,
        api_key: str,
        query: str = "cryptocurrency",
        interval: int = 60,
        max_articles: int = 10,
    ):
        super().__init__(interval)
        self.api_key = api_key
        self.query = query
        self.max_articles = max_articles
        self.base_url = "https://gnews.io/api/v4/search"

        logger.info("GNews Connector initialized | query='%s'", query)

    def run(self):
        iteration = 0

        while True:
            iteration += 1
            logger.info("GNews poll #%s", iteration)

            try:
                response = requests.get(
                    self.base_url,
                    params={
                        "q": self.query,
                        "token": self.api_key,
                        "lang": "en",
                        "max": self.max_articles,
                        "sortby": "publishedAt",
                    },
                    timeout=REQUEST_TIMEOUT,
                )

                response.raise_for_status()
                data = response.json()
                articles = data.get("articles", [])
                new_count = 0

                for article in articles:
                    url = article.get("url")
                    if not self._deduplicate(url):
                        continue

                    if not article.get("title") or not article.get("description"):
                        continue

                    new_count += 1

                    self.next(
                        title=article["title"],
                        content=article["description"],
                        url=url,
                        published_at=normalize_timestamp(article.get("publishedAt", "")),
                        source=article.get("source", {}).get("name", "GNews"),
                    )

                logger.info("✓ %s articles (%s new)", len(articles), new_count)

            except requests.exceptions.RequestException as exc:
                logger.error("GNews request failed: %s", exc)
            except Exception:
                logger.exception("Unexpected GNews error")

            self._sleep()
