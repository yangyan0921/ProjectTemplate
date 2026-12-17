from datetime import date
from catalog import CatalogError

LOAN_DAYS = 14
BLOCK_LIMIT = 50
COPY_CAP = 50
DAILY_RATE = 1


def blocked(balance):
    return balance > BLOCK_LIMIT


def fine(due, returned, n):
    return min(COPY_CAP, DAILY_RATE * max(0, (returned - due).days)) * quantity(n)


def quantity(n):
    if type(n) is not int or not 1 <= n <= 3:
        raise CatalogError("Choose 1, 2 or 3 copies.")
    return n


def valid_day(day):
    try:
        dt = date.fromisoformat(day)
        if dt.isoformat() == day:
            return dt
    except (TypeError, ValueError):
        pass
    raise CatalogError("Use a valid date in YYYY-MM-DD format.")
