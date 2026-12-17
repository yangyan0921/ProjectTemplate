from datetime import date, timedelta
import pytest
from policy import blocked, fine, quantity, valid_day

D = date(2026, 12, 1)


@pytest.mark.parametrize(
    "days,n,expected",
    [(-1, 1, 0), (0, 1, 0), (1, 1, 1), (10, 2, 20), (50, 1, 50), (80, 2, 100)],
)
def test_fine(days, n, expected):
    assert fine(D, D + timedelta(days=days), n) == expected


@pytest.mark.parametrize(
    "balance,expected", [(0, False), (49, False), (50, False), (51, True)]
)
def test_blocking_threshold(balance, expected):
    assert blocked(balance) is expected


@pytest.mark.parametrize("n", [0, -1, True, "1", 4, 1.5])
def test_bad_quantity(n):
    with pytest.raises(ValueError):
        quantity(n)


def test_calendar():
    assert valid_day("2024-02-29") == date(2024, 2, 29)
    for value in ("2026-02-29", "20261212", "yesterday", None):
        with pytest.raises(ValueError):
            valid_day(value)
