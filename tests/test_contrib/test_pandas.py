"""Tests for pandas utilities."""

import unittest

import numpy as np
import pandas as pd
from pandas.testing import assert_series_equal

import bioregistry.pandas as brpd


class TestPandasUtils(unittest.TestCase):
    """Tests for pandas utilities."""

    def setUp(self) -> None:
        """Set up the test case."""
        self.rows = [
            ("go", "0000001"),
            ("GO", "0000001"),
            ("go", "invalid"),
            ("go", "GO:0000001"),
            ("nopenope", "0000001"),
        ]
        self.columns = ["prefix", "identifier"]
        self.df = pd.DataFrame(self.rows, columns=self.columns)
        for column in self.columns:
            self.df[column] = self.df[column].astype("string")
        self.assert_df_types(self.df)

    def assert_df_types(self, df: pd.DataFrame) -> None:
        """Assert the types are correct."""
        self.assertIsInstance(df["prefix"].dtype, pd.StringDtype)
        self.assertIsInstance(df["identifier"].dtype, pd.StringDtype)

    def test_validate_prefixes(self) -> None:
        """Test normalizing prefixes."""
        columns: list[str | int] = ["prefix", 0]
        for column in columns:  # test both indexing techniques work
            res = brpd.validate_prefixes(self.df, column)
            self.assertIsInstance(res.dtype, pd.BooleanDtype)
            self.assertEqual([True, False, True, True, False], list(res))

    def test_normalize_prefixes(self) -> None:
        """Test validating prefixes."""
        brpd.normalize_prefixes(self.df, "prefix")
        self.assert_df_types(self.df)
        expected = pd.Series(["go", "go", "go", "go", np.nan], dtype="string", name="prefix")
        assert_series_equal(
            self.df["prefix"],
            expected,
            check_dtype=True,  # Check dtypes
            check_names=True,  # Check Series names
            check_index=True,  # Check indexes
            check_exact=True,  # Exact value comparison
        )

        res = brpd.validate_prefixes(self.df, "prefix")
        assert_series_equal(
            res,
            pd.Series([True, True, True, True, np.nan], dtype="boolean", name="prefix"),
            check_dtype=True,  # Check dtypes
            check_names=True,  # Check Series names
            check_index=True,  # Check indexes
            check_exact=True,  # Exact value comparison
        )

    def test_validate_identifiers(self) -> None:
        """Test validating identifiers."""
        res = brpd.validate_identifiers(self.df, "identifier", prefix_column="prefix")
        self.assertEqual([True, True, False, False, None], list(res))

    def test_identifiers_to_curies(self) -> None:
        """Test converting local unique identifiers to CURIEs."""
        rows = [
            ("go", "0000001"),
            ("GO", "0000002"),
            ("xxx", "yyy"),
        ]
        columns = ["prefix", "identifier"]
        df = pd.DataFrame(rows, columns=columns)

        brpd.identifiers_to_curies(
            df, column="identifier", prefix_column="prefix", normalize_prefixes_=False
        )
        processed_rows: list[tuple[str, str] | tuple[float, float]] = [
            ("go", "go:0000001"),
            ("GO", "GO:0000002"),
            ("xxx", "xxx:yyy"),
        ]
        self.assertEqual(processed_rows, [tuple(row) for row in df.values])

        df = pd.DataFrame(rows, columns=columns)
        brpd.identifiers_to_curies(
            df, column="identifier", prefix_column="prefix", normalize_prefixes_=True
        )
        assert_series_equal(
            pd.Series(["go", "go", np.nan], dtype="string", name="prefix"),
            df["prefix"],
            check_dtype=True,  # Check dtypes
            check_names=True,  # Check Series names
            check_index=True,  # Check indexes
            check_exact=True,  # Exact value comparison
        )
        assert_series_equal(
            pd.Series(["go:0000001", "go:0000002", np.nan], dtype="string", name="identifier"),
            df["identifier"],
            check_dtype=True,  # Check dtypes
            check_names=True,  # Check Series names
            check_index=True,  # Check indexes
            check_exact=True,  # Exact value comparison
        )

    def test_validate_curies(self) -> None:
        """Test validating CURIEs."""
        rows = [
            ("GO:0000001",),
            ("go:0000001",),
            ("nope:0000001",),
            ("go:GO:0000001",),
            ("go:go:0000001",),
            ("go:invalid",),
        ]
        columns = ["curie"]
        df = pd.DataFrame(rows, columns=columns)
        res = brpd.validate_curies(df, 0)
        self.assertIsInstance(res.dtype, pd.BooleanDtype)
        self.assertEqual([False, True, False, False, False, False], list(res))
