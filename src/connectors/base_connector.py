from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
import logging

logger = logging.getLogger(__name__)


class BaseConnector(ABC):
    """
    Abstract base class for all connectors.

    Defines a consistent interface for connecting to, reading from,
    and writing to data sources or destinations.
    """

    def __init__(self, config: Dict[str, Any]):
        self.config: Dict[str, Any] = config
        self._connection: Optional[Any] = None
        self._is_connected: bool = False

        if not self.validate_config():
            raise ValueError("Invalid connector configuration")

    # -------------------------------------------------
    # Lifecycle
    # -------------------------------------------------
    @abstractmethod
    def connect(self) -> None:
        """Establish a persistent connection."""
        raise NotImplementedError

    @abstractmethod
    def disconnect(self) -> None:
        """Close the persistent connection."""
        raise NotImplementedError

    @abstractmethod
    def test_connection(self) -> bool:
        """Test connectivity without persisting state."""
        raise NotImplementedError

    # -------------------------------------------------
    # Data Operations
    # -------------------------------------------------
    @abstractmethod
    def read_data(
        self,
        query: Optional[str] = None,
        **kwargs
    ) -> List[Dict[str, Any]]:
        """Read data from the source."""
        raise NotImplementedError

    @abstractmethod
    def write_data(
        self,
        data: List[Dict[str, Any]],
        **kwargs
    ) -> None:
        """Write data to the destination."""
        raise NotImplementedError

    # -------------------------------------------------
    # Metadata & Validation
    # -------------------------------------------------
    @property
    def is_connected(self) -> bool:
        return self._is_connected

    def validate_config(self) -> bool:
        required_fields = self.get_required_config_fields()
        missing = [f for f in required_fields if f not in self.config]

        if missing:
            logger.error(
                "Missing required configuration fields: %s",
                ", ".join(missing)
            )
            return False

        return True

    @abstractmethod
    def get_required_config_fields(self) -> List[str]:
        """Return required configuration keys."""
        raise NotImplementedError

    def get_schema(self) -> Optional[Dict[str, Any]]:
        """Optional schema metadata."""
        return None

    # -------------------------------------------------
    # Context Manager Support
    # -------------------------------------------------
    def __enter__(self):
        self.connect()
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        try:
            self.disconnect()
        except Exception:
            logger.exception("Error during connector shutdown")
