# Order Intake Bot

Practice project for the course **[Python for Testers in the AI Era](https://learnautomatedtesting.com/courses/python-for-testers/)** on learnautomatedtesting.com.

A small, realistic piece of process automation: supplier order emails come in, an LLM turns them into structured orders, business rules decide whether an order can be booked automatically, and the bot books it in the ERP or sends it to a human.

```
email (.eml) ──► LLM extraction ──► validation rules ──► ERP API
                     │                    │
              unusable answer        issues found
                     ▼                    ▼
                  failed            needs_review (human)
```

The point of the course is not the bot, but **proving it works**: unit tests for the rules, recorded LLM answers instead of live calls, contract tests against an ERP over real HTTP, and CI on every change.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python -m pytest -v          # 19 tests

python fake_erp.py           # terminal 1: a local stand-in for the ERP on http://localhost:8765
python -m intake samples/order-1.eml samples/order-2.eml samples/order-3.eml --today 2026-12-01
```

Expected result: order 1 is booked, order 2 needs review (price 10% above catalog), order 3 fails safely (the message is too vague).

By default the bot replays **recorded LLM answers** (`samples/*.llm.json`), so it runs without an API key and gives the same result every time. To use a real model: `export ANTHROPIC_API_KEY=...` and add `--llm anthropic`.

## Layout

| Path | What it is |
|---|---|
| `intake/sources.py` | Reads the text of an `.eml` or text file |
| `intake/llm.py` | `RecordedLLM` (tests, demos) and `AnthropicLLM` (real model) |
| `intake/extract.py` | Prompt + turning the LLM answer into an `Order` |
| `intake/validate.py` | Business rules: order number, dates, catalog, prices |
| `intake/erp.py` | Client for the ERP order API |
| `intake/pipeline.py` | One message in, one decision out: booked, needs_review or failed |
| `fake_erp.py` | Local fake ERP API for demos and contract tests |
| `tests/` | Unit, pipeline and contract tests |
