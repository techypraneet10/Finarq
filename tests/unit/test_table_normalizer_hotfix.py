"""Parameterized regression tests for Hotfix A: FinancialTableNormalizer."""

import pytest

from financial_rag.infrastructure.table.normalizer import FinancialTableNormalizer


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("($42.75)", -42.75),
        ("$(1,234.56)", -1234.56),
        ("(1,234.56)", -1234.56),
        ("-$42.75", -42.75),
        ("$-42.75", -42.75),
        ("\u2212$42.75", -42.75),
        ("$1,250.50", 1250.5),
        ("19.1%", 19.1),
        ("0", 0.0),
        ("$0.00", 0.0),
        ("—", None),
        ("-", None),
        ("N/A", None),
        ("", None),
        ("Revenue", None),
    ],
)
def test_parse_financial_number_hotfix(raw: str, expected: float | None) -> None:
    normalizer = FinancialTableNormalizer()
    assert normalizer.parse_financial_number(raw) == expected
