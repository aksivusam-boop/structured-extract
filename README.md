# structured-extract

Turn unstructured text into **validated Pydantic models** using an LLM — with a
**validate-then-repair loop** that makes the output reliable enough to drop into
a pipeline.

```
text ─► schema-guided prompt ─► LLM ─► pull JSON ─► validate ──ok──► typed object
                                          ▲                  │
                                          └──── repair ◄──fail┘  (re-prompt with the error)
```

## Usage

```python
from pydantic import BaseModel, Field
from structured_extract import extract
from structured_extract.backends import AnthropicBackend  # pip install anthropic

class Invoice(BaseModel):
    vendor: str
    total: float = Field(ge=0)
    due_date: str

invoice = extract(Invoice, raw_email_text, AnthropicBackend(model="claude-opus-4-8"))
print(invoice.total)   # a real float, validated
```

## Why it's robust

- **Schema-guided prompting** — the model is shown the exact JSON Schema derived
  from your Pydantic class.
- **Tolerant JSON extraction** — strips ```` ```json ```` fences and pulls the
  object out of any surrounding prose.
- **Self-repair** — on a validation error, it re-prompts with the specific error
  message and retries (configurable `max_retries`).
- **Fully testable offline** — `ScriptedBackend` lets you exercise the repair
  loop with no API key.

## Offline demo

```bash
pip install -r requirements.txt
python -m examples.demo
```

```
name='Ada Lovelace' age=36 email='ada@example.com'
typed age + 1 = 37
```

## Tests

```bash
python -m unittest discover -s tests -v
```

## License

MIT — see [LICENSE](LICENSE).
