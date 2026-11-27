import json
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def catalog():
    return json.loads((ROOT / "data" / "catalog.json").read_text())


@pytest.fixture
def today():
    # A fixed "today" keeps date rules reproducible: no test that passes in November and fails in January.
    return date(2026, 12, 1)


class InMemoryErp:
    """Stands in for ErpClient in unit tests: no network, and you can inspect what was booked."""

    def __init__(self, refuse: bool = False):
        self.booked = []
        self.refuse = refuse

    def book_order(self, order):
        from intake.erp import ErpError

        if self.refuse:
            raise ErpError(f"ERP refused order {order.order_number}: 503 maintenance")
        self.booked.append(order)
        return f"ERP-{1000 + len(self.booked)}"


@pytest.fixture
def erp():
    return InMemoryErp()
