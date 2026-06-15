"""Completion backends for extraction.

A backend just maps a prompt to raw text. ``ScriptedBackend`` returns canned
responses so the extraction + repair logic can be tested deterministically;
``AnthropicBackend`` calls the real Messages API.
"""
from __future__ import annotations

from typing import Protocol


class Backend(Protocol):
    def complete(self, prompt: str) -> str: ...


class ScriptedBackend:
    """Return pre-baked responses in order (great for testing the repair loop)."""

    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)
        self._i = 0

    def complete(self, prompt: str) -> str:
        if self._i >= len(self._responses):
            raise AssertionError("ScriptedBackend ran out of responses")
        out = self._responses[self._i]
        self._i += 1
        return out


class AnthropicBackend:
    """Call the Anthropic Messages API. Requires ``pip install anthropic``."""

    def __init__(self, model: str = "claude-opus-4-8", max_tokens: int = 1024) -> None:
        self.model = model
        self.max_tokens = max_tokens

    def complete(self, prompt: str) -> str:
        import anthropic  # lazy import

        client = anthropic.Anthropic()
        resp = client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            messages=[{"role": "user", "content": prompt}],
        )
        return "".join(b.text for b in resp.content if b.type == "text")
