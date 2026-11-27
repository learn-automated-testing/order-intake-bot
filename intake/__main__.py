"""Usage: python -m intake samples/order-1.eml [--llm recorded|anthropic] [--erp http://localhost:8765]"""
import argparse
import json
import logging
from datetime import date
from pathlib import Path

from .erp import ErpClient
from .llm import AnthropicLLM, RecordedLLM
from .pipeline import process
from .sources import read_message


def main() -> int:
    parser = argparse.ArgumentParser(prog="python -m intake")
    parser.add_argument("message", nargs="+")
    parser.add_argument("--llm", choices=["recorded", "anthropic"], default="recorded")
    parser.add_argument("--erp", default="http://localhost:8765")
    parser.add_argument("--today", default=None, help="YYYY-MM-DD, for reproducible demos")
    args = parser.parse_args()

    logging.basicConfig(level=logging.INFO, format="%(levelname)-7s %(message)s")
    catalog = json.loads(Path("data/catalog.json").read_text())
    today = date.fromisoformat(args.today) if args.today else date.today()
    erp = ErpClient(args.erp)

    exit_code = 0
    for path in args.message:
        llm = RecordedLLM.for_sample(path) if args.llm == "recorded" else AnthropicLLM()
        result = process(read_message(path), llm, erp, catalog, today)
        print(f"{path}: {result.status}" + (f" ({result.erp_id})" if result.erp_id else ""))
        exit_code |= result.status == "failed"
    return exit_code


raise SystemExit(main())
