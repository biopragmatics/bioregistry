"""Test for validation utilities."""

import unittest

from bioregistry.validate import Diagnostic, validate_jsonld

TEST_CONTEXT = {
    "@context": {
        "GO": "https://purl.obolibrary.org/obo/GO_",
        "nope": "https://example.org/nope/",
    }
}


class TestValidation(unittest.TestCase):
    """Test case for validation utilities."""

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
        messages = validate_jsonld(TEST_CONTEXT, unnormalized_severity="error", use_preferred=False)
        self.assert_messages_equal(
            [
                Diagnostic(
                    prefix="GO",
                    uri_prefix="https://purl.obolibrary.org/obo/GO_",
                    solution="Switch to prefix: go",
                    error="non-standard CURIE prefix",
                    level="error",
                ),
                Diagnostic(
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
        messages = validate_jsonld(
            TEST_CONTEXT, unnormalized_severity="warning", use_preferred=False
        )
        self.assert_messages_equal(
            [
                Diagnostic(
                    prefix="GO",
                    uri_prefix="https://purl.obolibrary.org/obo/GO_",
                    solution="Switch to prefix: go",
                    error="non-standard CURIE prefix",
                    level="warning",
                ),
                Diagnostic(
                    prefix="nope",
                    uri_prefix="https://example.org/nope/",
                    error="unknown CURIE prefix",
                    level="error",
                ),
            ],
            messages,
        )

    def assert_messages_equal(self, expected: list[Diagnostic], actual: list[Diagnostic]) -> None:
        """Assert a list of messages are equal by dumping them from Pydantic to dicts first."""
        self.assertEqual(
            [m.model_dump() for m in expected],
            [m.model_dump() for m in actual],
        )
