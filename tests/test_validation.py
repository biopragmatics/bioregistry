"""Test for validation utilities."""

import unittest
from collections.abc import Mapping
from typing import ClassVar

import bioregistry
from bioregistry.validate.utils import Message, validate_jsonld

TEST_CONTEXT = {
    "@context": {
        "GO": "https://purl.obolibrary.org/obo/GO_",
        "nope": "https://example.org/nope/",
    }
}


class TestValidation(unittest.TestCase):
    """Test case for validation utilities."""

    rpm: ClassVar[Mapping[str, str]]

    @classmethod
    def setUpClass(cls) -> None:
        """Set up the test case with a reusable reverse prefix map."""
        cls.rpm = bioregistry.manager.get_reverse_prefix_map()

    def test_reverse_prefix_map_with_embedded_namespace(self) -> None:
        manager = bioregistry.Manager(
            registry={
                "one": bioregistry.Resource(
                    prefix="one",
                    uri_format="https://example.org/one/$1",
                    banana="LOCAL",
                    banana_peel="-",
                ),
                "two": bioregistry.Resource(
                    prefix="two",
                    uri_format="https://example.org/two/LOCAL-$1",
                    banana="LOCAL",
                    banana_peel="-",
                ),
                "plain": bioregistry.Resource(
                    prefix="plain", uri_format="https://example.org/plain/$1"
                ),
                "fragment": bioregistry.Resource(
                    prefix="fragment",
                    uri_format="https://example.org/resource#LOCAL-$1",
                    banana="LOCAL",
                    banana_peel="-",
                ),
                "segment": bioregistry.Resource(
                    prefix="segment",
                    uri_format="https://example.org/partialLOCAL-$1",
                    banana="LOCAL",
                    banana_peel="-",
                ),
            },
            metaregistry={},
            collections={},
            contexts={},
        )
        rpm = manager.get_reverse_prefix_map()
        self.assertEqual("one", rpm["https://example.org/one/"])
        self.assertEqual("one", rpm["https://example.org/one/LOCAL-"])
        self.assertEqual("two", rpm["https://example.org/two/"])
        self.assertEqual("two", rpm["https://example.org/two/LOCAL-"])
        self.assertEqual("plain", rpm["https://example.org/plain/"])
        self.assertNotIn("https://example.org/plain/LOCAL-", rpm)
        self.assertEqual("fragment", rpm["https://example.org/resource#"])
        self.assertEqual("segment", rpm["https://example.org/partialLOCAL-"])
        self.assertNotIn("https://example.org/partial", rpm)

    def test_validate_jsonld_exceptions(self) -> None:
        """Test errors when validating JSON-LD."""
        with self.assertRaises(TypeError):
            validate_jsonld(None)  # type:ignore
        with self.assertRaises(TypeError):
            validate_jsonld({})
        with self.assertRaises(TypeError):
            validate_jsonld({"@context": None})  # type:ignore

    def test_validate_jsonld(self) -> None:
        """Test validating JSON-LD."""
        messages = validate_jsonld(TEST_CONTEXT, strict=True, rpm=self.rpm)
        self.assert_messages_equal(
            [
                Message(
                    prefix="GO",
                    uri_prefix="https://purl.obolibrary.org/obo/GO_",
                    solution="Switch to standard prefix: go",
                    error="non-standard CURIE prefix",
                    level="error",
                ),
                Message(
                    prefix="nope",
                    uri_prefix="https://example.org/nope/",
                    error="unknown CURIE prefix",
                    level="error",
                ),
            ],
            messages,
        )

    def test_json_ld_non_strict(self) -> None:
        """Test non-strict validation of JSON-LD."""
        messages = validate_jsonld(TEST_CONTEXT, strict=False, rpm=self.rpm)
        self.assert_messages_equal(
            [
                Message(
                    prefix="GO",
                    uri_prefix="https://purl.obolibrary.org/obo/GO_",
                    solution="Switch to standard prefix: go",
                    error="non-standard CURIE prefix",
                    level="warning",
                ),
                Message(
                    prefix="nope",
                    uri_prefix="https://example.org/nope/",
                    error="unknown CURIE prefix",
                    level="error",
                ),
            ],
            messages,
        )

    def assert_messages_equal(self, expected: list[Message], actual: list[Message]) -> None:
        """Assert a list of messages are equal by dumping them from Pydantic to dicts first."""
        self.assertEqual(
            [m.model_dump() for m in expected],
            [m.model_dump() for m in actual],
        )
