import unittest

from pydantic import BaseModel, Field

from structured_extract import (
    ExtractionError,
    ScriptedBackend,
    extract,
    extract_json,
)


class Person(BaseModel):
    name: str
    age: int = Field(ge=0)


class TestExtractJson(unittest.TestCase):
    def test_plain_object(self):
        self.assertEqual(extract_json('{"a": 1}'), '{"a": 1}')

    def test_strips_code_fence(self):
        raw = '```json\n{"a": 1}\n```'
        self.assertEqual(extract_json(raw).strip(), '{"a": 1}')

    def test_pulls_object_from_surrounding_prose(self):
        raw = 'Sure! Here you go: {"a": 1} hope that helps'
        self.assertEqual(extract_json(raw), '{"a": 1}')


class TestExtract(unittest.TestCase):
    def test_valid_first_try(self):
        backend = ScriptedBackend(['{"name": "Bob", "age": 40}'])
        person = extract(Person, "Bob is 40", backend)
        self.assertEqual(person.name, "Bob")
        self.assertEqual(person.age, 40)

    def test_repairs_invalid_then_succeeds(self):
        backend = ScriptedBackend(
            ['{"name": "Bob", "age": -5}', '{"name": "Bob", "age": 40}']
        )
        person = extract(Person, "Bob is 40", backend, max_retries=1)
        self.assertEqual(person.age, 40)

    def test_gives_up_after_retries(self):
        backend = ScriptedBackend(["not json", "still not json"])
        with self.assertRaises(ExtractionError):
            extract(Person, "junk", backend, max_retries=1)


if __name__ == "__main__":
    unittest.main()
