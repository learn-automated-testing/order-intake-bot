from dataclasses import dataclass, field
from datetime import date


@dataclass(frozen=True)
class OrderLine:
    sku: str
    quantity: int
    unit_price: float


@dataclass(frozen=True)
class Order:
    supplier: str
    order_number: str
    delivery_date: date
    lines: tuple[OrderLine, ...] = field(default_factory=tuple)

    @property
    def total(self) -> float:
        return round(sum(line.quantity * line.unit_price for line in self.lines), 2)
