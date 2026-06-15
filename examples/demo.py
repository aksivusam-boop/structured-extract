"""Offline demo: a scripted backend 'extracts' a contact. Run: python -m examples.demo

The first response is intentionally invalid (age as a string) to show the repair
loop correcting it on the second attempt.
"""
from pydantic import BaseModel, Field

from structured_extract import ScriptedBackend, extract


class Contact(BaseModel):
    name: str
    age: int = Field(ge=0)
    email: str


backend = ScriptedBackend(
    [
        '{"name": "Ada Lovelace", "age": "thirty-six", "email": "ada@example.com"}',  # invalid
        '{"name": "Ada Lovelace", "age": 36, "email": "ada@example.com"}',            # fixed
    ]
)

contact = extract(Contact, "Ada Lovelace, 36, ada@example.com", backend)
print(contact)
print("typed age + 1 =", contact.age + 1)
