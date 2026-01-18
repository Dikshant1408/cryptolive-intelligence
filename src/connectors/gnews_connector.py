import os
import requests
import logging
from typing import List, Dict, Optional
from datetime import datetime

logger = logging.getLogger(__name__)


class GNewsConnector:
    """
    Connector for the GNews API.
    Handles searching news, fetching top headlines,
    and normalizing articles for downstream pipelines.
    """

    BASE_URL = "https://gnews.io/api/v4"
    TIMEOUT = 10  # seconds

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GNEWS_API_KEY")

        if not self.api_key:
            raise ValueError("GNews API key is required")

        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "CryptoLive-Intelligence/1.0"
        })

    # -------------------------------------------------
    # API Calls
    # -------------------------------------------------
    def search_news(
        self,
        query: str,
        lang: str = "en",
        country: str = "us",
        max_results: int = 10
    ) -> Dict:
        """Search news articles by keyword."""
        return self._get(
            "/search",
            params={
                "q": query,
                "lang": lang,
                "country": country,
                "max": max_results
            }
        )

    def get_top_headlines(
        self,
        category: Optional[str] = None,
        lang: str = "en",
        country: str = "us",
        max_results: int = 10
    ) -> Dict:
        """Fetch top headlines."""
        params = {
            "lang": lang,
            "country": country,
            "max": max_results
        }

        if category:
            params["category"] = category

        return self._get("/top-headlines", params=params)

    # -------------------------------------------------
    # Helpers
    # -------------------------------------------------
    def _get(self, endpoint: str, params: Dict) -> Dict:
        """Internal GET request handler with validation."""
        url = f"{self.BASE_URL}{endpoint}"
        params["apikey"] = self.api_key

        try:
            response = self.session.get(url, params=params, timeout=self.TIMEOUT)
            response.raise_for_status()
            return response.json()

        except requests.exceptions.Timeout:
            logger.error("GNews request timed out")
            raise

        except requests.exceptions.HTTPError as exc:
            logger.error("GNews HTTP error: %s", exc.response.text)
            raise

        except requests.exceptions.RequestException as exc:
            logger.error("GNews request failed: %s", exc)
            raise

    # -------------------------------------------------
    # Normalization
    # -------------------------------------------------
    def format_articles(self, news_data: Dict) -> List[Dict]:
        """Normalize articles into a consistent schema."""
        if not news_data or "articles" not in news_data:
            return []

        articles = []
        for article in news_data["articles"]:
            articles.append({
                "title": article.get("title"),
                "description": article.get("description"),
                "url": article.get("url"),
                "source": article.get("source", {}).get("name"),
                "published_at": self._parse_datetime(article.get("publishedAt")),
                "image": article.get("image")
            })

        return articles

    @staticmethod
    def _parse_datetime(value: Optional[str]) -> Optional[str]:
        """Normalize ISO timestamps."""
        try:
            return datetime.fromisoformat(value.replace("Z", "+00:00")).isoformat()
        except Exception:
            return None
