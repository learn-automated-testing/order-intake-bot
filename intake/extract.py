"""Ask an LLM to turn a free-text order message into a structured Order."""
import json
from datetime import date

from .llm import LLM
from .models import Order, OrderLine

PROMPT = """Extract the purchase order from the message below.
Answer with JSON only, no other text, in exactly this shape:
{{"supplier": str, "order_number": str, "delivery_date": "YYYY-MM-DD",
  "lines": [{{"sku": str, "quantity": int, "unit_price": number}}]}}
If a field is missing in the message, use null. Do not guess.

Message:
{message}"""


class ExtractionError(ValueError):
    """The LLM answer could not be turned into an Order."""


def extract_order(message: str, llm: LLM) -> Order:
    answer = llm.complete(PROMPT.format(message=message))
    try:
        data = json.loads(answer)
        lines = tuple(
            OrderLine(sku=str(line["sku"]), quantity=int(line["quantity"]), unit_price=float(line["unit_price"]))
            for line in data["lines"]
        )
        return Order(
            supplier=str(data["supplier"]),
            order_number=str(data.get("order_number") or ""),
            delivery_date=date.fromisoformat(data["delivery_date"]),
            lines=lines,
        )
    except (json.JSONDecodeError, KeyError, TypeError, ValueError) as error:
        raise ExtractionError(f"Could not read the LLM answer as an order: {error}") from error
