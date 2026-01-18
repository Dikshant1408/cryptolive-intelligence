# file: market_connector.py

import os
import logging
from typing import Dict, List, Optional
from datetime import datetime

import requests
from requests import Session, Response


logger = logging.getLogger(__name__)


class MarketConnector:
    """
    Connector for interacting with market data and trading APIs.
    """

    DEFAULT_BASE_URL = "https://api.example-market.com/v1"
    TIMEOUT = 10  # seconds

    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
    ):
        self.api_key = api_key or os.getenv("MARKET_API_KEY")
        self.base_url = base_url or self.DEFAULT_BASE_URL

        if not self.base_url:
            raise ValueError("Base URL is required")

        self.session: Session = requests.Session()
        self._configure_session()

    # -------------------------------------------------
    # Session & Helpers
    # -------------------------------------------------
    def _configure_session(self) -> None:
        headers = {
            "Accept": "application/json",
            "User-Agent": "MarketConnector/1.0",
        }

        if self.api_key:
            headers["Authorization"] = f"Bearer {self.api_key}"

        self.session.headers.update(headers)

    def _handle_response(self, response: Response) -> Dict:
        response.raise_for_status()
        return response.json()

    # -------------------------------------------------
    # Market Data
    # -------------------------------------------------
    def get_market_data(self, symbol: str) -> Dict:
        """Fetch current market quote for a symbol."""
        if not symbol:
            raise ValueError("Symbol must not be empty")

        try:
            url = f"{self.base_url}/quote/{symbol}"
            response = self.session.get(url, timeout=self.TIMEOUT)
            return self._handle_response(response)

        except requests.exceptions.RequestException as exc:
            logger.exception("Failed to fetch market data for %s", symbol)
            raise RuntimeError("Market data request failed") from exc

    def get_historical_data(
        self,
        symbol: str,
        period: str = "1d",
    ) -> List[Dict]:
        """Fetch historical market data."""
        if not symbol:
            raise ValueError("Symbol must not be empty")

        try:
            url = f"{self.base_url}/history/{symbol}"
            response = self.session.get(
                url,
                params={"period": period},
                timeout=self.TIMEOUT,
            )
            data = self._handle_response(response)
            return data.get("data", [])

        except requests.exceptions.RequestException as exc:
            logger.exception("Failed to fetch historical data for %s", symbol)
            raise RuntimeError("Historical data request failed") from exc

    # -------------------------------------------------
    # Trading
    # -------------------------------------------------
    def place_order(
        self,
        symbol: str,
        quantity: float,
        order_type: str = "market",
        side: str = "buy",
    ) -> Dict:
        """Place a trading order."""
        if quantity <= 0:
            raise ValueError("Quantity must be greater than zero")

        payload = {
            "symbol": symbol,
            "quantity": quantity,
            "type": order_type,
            "side": side,
            "timestamp": datetime.utcnow().isoformat(),
        }

        try:
            url = f"{self.base_url}/orders"
            response = self.session.post(
                url,
                json=payload,
                timeout=self.TIMEOUT,
            )
            return self._handle_response(response)

        except requests.exceptions.RequestException as exc:
            logger.exception("Order placement failed for %s", symbol)
            raise RuntimeError("Order placement failed") from exc

    # -------------------------------------------------
    # Account
    # -------------------------------------------------
    def get_account_balance(self) -> Dict:
        """Retrieve account balance."""
        try:
            url = f"{self.base_url}/account/balance"
            response = self.session.get(url, timeout=self.TIMEOUT)
            return self._handle_response(response)

        except requests.exceptions.RequestException as exc:
            logger.exception("Failed to fetch account balance")
            raise RuntimeError("Account balance request failed") from exc

    # -------------------------------------------------
    # Lifecycle
    # -------------------------------------------------
    def close(self) -> None:
        """Close HTTP session."""
        self.session.close()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
