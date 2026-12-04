"""Test for validation utilities."""

import unittest

from curies.validate import Diagnostic, assert_diagnostics_equal

from bioregistry.validate import validate_prefix_map


class TestValidation(unittest.TestCase):
    """Test case for validation utilities."""

    def test_validate_prefix_map(self) -> None:
        """Test validating a prefix map."""
        diagnostics = validate_prefix_map(
            {
                "GO": "https://purl.obolibrary.org/obo/GO_",
                "nope": "https://example.org/nope/",
            },
            unnormalized_severity="error",
            use_preferred=False,
        )
        self.assert_diagnostics_equal(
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
            diagnostics,
        )

    def test_validate_prefix_map_non_strict(self) -> None:
        """Test non-strict validation of a prefix map."""
        diagnostics = validate_prefix_map(
            {
                "GO": "https://purl.obolibrary.org/obo/GO_",
                "nope": "https://example.org/nope/",
            },
            unnormalized_severity="warning",
            use_preferred=False,
        )
        self.assert_diagnostics_equal(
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
            diagnostics,
        )

    def assert_diagnostics_equal(
        self, expected: list[Diagnostic], actual: list[Diagnostic]
    ) -> None:
        """Assert a list of diagnostics are equal by dumping them from Pydantic to dicts first."""
        assert_diagnostics_equal(self, expected, actual)
