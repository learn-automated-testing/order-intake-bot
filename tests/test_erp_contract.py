"""Contract tests: the real ErpClient against the fake ERP over real HTTP."""
import threading
from datetime import date

import pytest

from fake_erp import serve
from intake.erp import ErpClient, ErpError
from intake.models import Order, OrderLine

pytestmark = pytest.mark.contract


@pytest.fixture
def erp_url():
    server = serve(port=0)  # port 0: the OS picks a free port
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


ORDER = Order("Outdoor Supply BV", "PO-20417", date(2026, 12, 14), (OrderLine("TENT-2P", 10, 189.00),))


def test_booking_returns_an_erp_id(erp_url):
    assert ErpClient(erp_url).book_order(ORDER) == "ERP-1001"


def test_booking_the_same_order_twice_is_refused(erp_url):
    client = ErpClient(erp_url)
    client.book_order(ORDER)
    with pytest.raises(ErpError, match="409"):
        client.book_order(ORDER)
