from functools import lru_cache

from app.config import settings
from app.data_sources.base import DataSource
from app.data_sources.mock_source import MockSource

__all__ = ["DataSource", "MockSource", "get_data_source"]


@lru_cache(maxsize=1)
def get_data_source() -> DataSource:
    """Single shared DataSource instance, chosen by DATA_SOURCE env var.

    Only "mock" is wired up in this phase. binance/mt5 are added in later
    phases behind this same switch, so nothing above this layer changes.
    """
    source = settings.DATA_SOURCE.lower()
    if source == "mock":
        return MockSource()
    raise NotImplementedError(
        f"DATA_SOURCE={source!r} is not implemented yet. Use DATA_SOURCE=mock for now."
    )
