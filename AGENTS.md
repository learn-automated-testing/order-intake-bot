# Working on this repository (for AI agents and people)

- Run `python -m pytest` before and after every change. All tests must pass.
- Never call a real LLM or a real ERP from tests. Use `RecordedLLM` and `InMemoryErp` or the fake ERP.
- Business rules live in `intake/validate.py` only. A rule change needs a test that fails without it.
- Do not change an expected value in a test to make it pass. If a test fails, explain why first.
- Dates: pass `today` in; never call `date.today()` inside the rules.
