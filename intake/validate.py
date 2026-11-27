"""Business rules: decide whether an extracted order can be booked without a human."""
import re
from datetime import date

from .models import Order

ORDER_NUMBER = re.compile(r"^PO-\d{5}$")
MAX_PRICE_DEVIATION = 0.05  # 5 % above or below the catalog price


def validate(order: Order, catalog: dict, today: date) -> list[str]:
    """Return a list of issues. An empty list means the order can be booked automatically."""
    issues = []
    if not ORDER_NUMBER.match(order.order_number):
        issues.append(f"Order number {order.order_number!r} does not match PO-12345")
    if order.delivery_date < today:
        issues.append(f"Delivery date {order.delivery_date} is in the past")
    if not order.lines:
        issues.append("Order has no lines")
    for line in order.lines:
        item = catalog.get(line.sku)
        if item is None:
            issues.append(f"Unknown SKU {line.sku}")
            continue
        if line.quantity <= 0:
            issues.append(f"{line.sku}: quantity must be at least 1, got {line.quantity}")
        deviation = abs(line.unit_price - item["price"]) / item["price"]
        if deviation > MAX_PRICE_DEVIATION:
            issues.append(f"{line.sku}: price {line.unit_price:.2f} differs {deviation:.0%} from catalog {item['price']:.2f}")
    return issues
