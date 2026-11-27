"""LLM clients. The pipeline only needs something with complete(prompt) -> str."""
import json
import os
from pathlib import Path
from typing import Protocol

import requests


class LLM(Protocol):
    def complete(self, prompt: str) -> str: ...


class RecordedLLM:
    """Replays a recorded LLM answer. Used in tests and for demos without an API key."""

    def __init__(self, answer: str):
        self.answer = answer
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        return self.answer

    @classmethod
    def for_sample(cls, message_path: str | Path) -> "RecordedLLM":
        recording = Path(message_path).with_suffix(".llm.json")
        return cls(recording.read_text(encoding="utf-8"))


class AnthropicLLM:
    """Calls the Anthropic Messages API. Needs ANTHROPIC_API_KEY."""

    def __init__(self, model: str = "claude-haiku-5-5", timeout: float = 30):
        self.key = os.environ["ANTHROPIC_API_KEY"]
        self.model = model
        self.timeout = timeout

    def complete(self, prompt: str) -> str:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"x-api-key": self.key, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            data=json.dumps({"model": self.model, "max_tokens": 1024, "messages": [{"role": "user", "content": prompt}]}),
            timeout=self.timeout,
        )
        response.raise_for_status()
        return response.json()["content"][0]["text"]
