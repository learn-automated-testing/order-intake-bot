"""Client for the ERP's order API (in this project: the local fake ERP in fake_erp.py)."""
from dataclasses import asdict

import requests

from .models import Order


class ErpError(RuntimeError):
    pass


class ErpClient:
    def __init__(self, base_url: str, timeout: float = 10):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

    def book_order(self, order: Order) -> str:
        payload = asdict(order)
        payload["delivery_date"] = order.delivery_date.isoformat()
        response = requests.post(f"{self.base_url}/orders", json=payload, timeout=self.timeout)
        if response.status_code != 201:
            raise ErpError(f"ERP refused order {order.order_number}: {response.status_code} {response.text}")
        return response.json()["erp_id"]
