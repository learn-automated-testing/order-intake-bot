"""A tiny stand-in for the ERP order API. Run: python fake_erp.py  (listens on http://localhost:8765)"""
import json
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from itertools import count

class Handler(BaseHTTPRequestHandler):
    # Each server gets its own copy of these (see serve()), so tests never share orders.
    ids = None
    orders = None

    def do_POST(self):
        if self.path != "/orders":
            return self._send(404, {"error": "not found"})
        order = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if order["order_number"] in self.orders:
            return self._send(409, {"error": f"order {order['order_number']} already exists"})
        erp_id = f"ERP-{next(self.ids)}"
        self.orders[order["order_number"]] = {**order, "erp_id": erp_id}
        self._send(201, {"erp_id": erp_id})

    def do_GET(self):
        if self.path == "/orders":
            return self._send(200, list(self.orders.values()))
        self._send(404, {"error": "not found"})

    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def serve(port: int = 8765) -> HTTPServer:
    """A fresh fake ERP with its own empty order book."""
    handler = type("FreshHandler", (Handler,), {"ids": count(1001), "orders": {}})
    return HTTPServer(("127.0.0.1", port), handler)


if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8765
    print(f"Fake ERP listening on http://localhost:{port}")
    serve(port).serve_forever()
