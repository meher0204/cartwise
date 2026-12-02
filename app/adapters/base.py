from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass

from ..models import Fees, Product


@dataclass
class Location:
    pincode: str
    lat: float | None = None
    lng: float | None = None


class AppAdapter(ABC):
    """One adapter per app. Everything app-specific (URLs, headers, parsing) lives in the
    subclass, so when an app changes you only fix one file."""

    name: str = "base"

    @abstractmethod
    def search(self, query: str, location: Location) -> list[Product]:
        """Return candidate products for `query` as available at `location`."""

    @abstractmethod
    def fees(self, location: Location) -> Fees:
        """Fee rules for this app at this location."""
