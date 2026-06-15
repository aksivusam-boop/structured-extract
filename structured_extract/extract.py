"""Extract validated Pydantic models from unstructured text via an LLM.

The flow:

1. Build a prompt embedding the target model's JSON schema.
2. Ask the backend for JSON.
3. Pull the JSON out of whatever the model returned (tolerating code fences).
4. Validate against the Pydantic model.
5. On a validation/parse error, re-prompt with the error message (repair) up to
   ``max_retries`` times.

This 'validate then repair' loop is what makes LLM extraction reliable enough to
put in a pipeline.
"""
from __future__ import annotations

import json
from typing import TypeVar

from pydantic import BaseModel, ValidationError

from .backends import Backend

T = TypeVar("T", bound=BaseModel)


class ExtractionError(Exception):
    """Raised when extraction fails after exhausting retries."""


def build_prompt(schema: type[BaseModel], text: str) -> str:
    json_schema = json.dumps(schema.model_json_schema(), indent=2)
    return (
        "Extract the requested fields from the text and return ONLY a JSON object "
        "that conforms to this JSON Schema. Do not include prose or code fences.\n\n"
        f"JSON Schema:\n{json_schema}\n\n"
        f"Text:\n\"\"\"\n{text}\n\"\"\"\n\nJSON:"
    )


def build_repair_prompt(schema: type[BaseModel], text: str, bad: str, error: str) -> str:
    return (
        build_prompt(schema, text)
        + f"\n\nYour previous answer was invalid:\n{bad}\n\n"
        f"It failed validation with:\n{error}\n\n"
        "Return corrected JSON only."
    )


def extract_json(raw: str) -> str:
    """Best-effort pull of a JSON object out of a model response."""
    s = raw.strip()
    if s.startswith("```"):
        # strip a ```json ... ``` fence
        s = s.split("```", 2)[1] if s.count("```") >= 2 else s.strip("`")
        if s.lstrip().lower().startswith("json"):
            s = s.lstrip()[4:]
    start, end = s.find("{"), s.rfind("}")
    if start != -1 and end != -1 and end > start:
        return s[start : end + 1]
    return s.strip()


def extract(
    schema: type[T],
    text: str,
    backend: Backend,
    *,
    max_retries: int = 2,
) -> T:
    prompt = build_prompt(schema, text)
    last_error: Exception | None = None

    for _ in range(max_retries + 1):
        raw = backend.complete(prompt)
        payload = extract_json(raw)
        try:
            return schema.model_validate_json(payload)
        except (ValidationError, ValueError) as exc:
            last_error = exc
            prompt = build_repair_prompt(schema, text, raw, str(exc))

    raise ExtractionError(
        f"could not extract valid {schema.__name__} after {max_retries + 1} attempts"
    ) from last_error
