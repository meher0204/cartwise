from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass(frozen=True)
class Size:
    """A pack size normalised to a base unit: grams, millilitres or pieces."""
    value: float
    unit: str  # "g" | "ml" | "pc"


@dataclass
class ItemRequest:
    """One line of the user's shopping list, after parsing."""
    raw: str
    query: str                      # name without quantity/size, e.g. "amul taaza milk"
    count: int = 1                  # how many packs the user wants
    size: Optional[Size] = None     # requested pack size, if the user gave one


@dataclass
class Product:
    """One candidate product returned by an app's search."""
    app: str
    name: str
    price: float                    # selling price per pack
    mrp: Optional[float] = None
    size: Optional[Size] = None
    in_stock: bool = True
    url: Optional[str] = None


@dataclass
class Fees:
    """Per-app fee rules. The numbers in the mock adapters are PLACEHOLDERS,
    not the real current fees. Fill in real values (or scrape them from the cart)."""
    delivery_fee: float = 0.0
    handling_fee: float = 0.0
    small_cart_fee: float = 0.0
    small_cart_threshold: float = 0.0     # subtotal below this -> small_cart_fee applies
    free_delivery_above: Optional[float] = None  # subtotal at/above this -> no delivery fee

    def total_for(self, subtotal: float) -> float:
        if subtotal <= 0:
            return 0.0
        fee = self.handling_fee
        if self.free_delivery_above is None or subtotal < self.free_delivery_above:
            fee += self.delivery_fee
        if subtotal < self.small_cart_threshold:
            fee += self.small_cart_fee
        return fee


@dataclass
class Match:
    request: ItemRequest
    product: Product
    score: float                    # fuzzy name-match score, 0-100

    @property
    def line_total(self) -> float:
        return self.product.price * self.request.count


@dataclass
class CartResult:
    app: str
    matches: list[Match] = field(default_factory=list)
    missing: list[ItemRequest] = field(default_factory=list)
    fees: float = 0.0

    @property
    def subtotal(self) -> float:
        return sum(m.line_total for m in self.matches)

    @property
    def total(self) -> float:
        return self.subtotal + self.fees

    @property
    def complete(self) -> bool:
        return not self.missing
