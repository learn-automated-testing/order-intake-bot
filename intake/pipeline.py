"""One message in, one decision out: booked, needs_review or failed."""
import logging
from dataclasses import dataclass, field
from datetime import date

from .erp import ErpClient, ErpError
from .extract import ExtractionError, extract_order
from .llm import LLM
from .validate import validate

log = logging.getLogger("intake")


@dataclass
class Result:
    status: str  # "booked" | "needs_review" | "failed"
    order_number: str | None = None
    erp_id: str | None = None
    issues: list[str] = field(default_factory=list)


def process(message: str, llm: LLM, erp: ErpClient, catalog: dict, today: date) -> Result:
    try:
        order = extract_order(message, llm)
    except ExtractionError as error:
        log.error("extraction failed: %s", error)
        return Result("failed", issues=[str(error)])

    issues = validate(order, catalog, today)
    if issues:
        log.warning("order %s needs review: %s", order.order_number, "; ".join(issues))
        return Result("needs_review", order.order_number, issues=issues)

    try:
        erp_id = erp.book_order(order)
    except ErpError as error:
        log.error("booking failed: %s", error)
        return Result("failed", order.order_number, issues=[str(error)])

    log.info("order %s booked as %s (total %.2f)", order.order_number, erp_id, order.total)
    return Result("booked", order.order_number, erp_id)
