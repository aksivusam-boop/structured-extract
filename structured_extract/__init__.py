"""structured-extract: turn unstructured text into validated Pydantic models.

Schema-guided prompting + a validate-then-repair loop, with a pluggable backend
so the logic is fully testable offline.
"""
from .backends import AnthropicBackend, Backend, ScriptedBackend
from .extract import (
    ExtractionError,
    build_prompt,
    build_repair_prompt,
    extract,
    extract_json,
)

__all__ = [
    "AnthropicBackend",
    "Backend",
    "ScriptedBackend",
    "ExtractionError",
    "build_prompt",
    "build_repair_prompt",
    "extract",
    "extract_json",
]
__version__ = "0.1.0"
