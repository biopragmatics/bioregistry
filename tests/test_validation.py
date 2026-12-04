"""Test for validation utilities."""

import unittest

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
        self.assertEqual(2, len(diagnostics))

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
        self.assertEqual(2, len(diagnostics))
