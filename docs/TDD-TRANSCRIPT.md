# G6 circulation policy TDD transcript

[Acceptance checklist](acceptance.md) · [Verification results](verification.md)

**Date**　17 December 2026

This transcript covers test-driven development (TDD) of the independent [circulation policy module](../policy.py). All three phases ran the same [policy tests](../tests/test_policy.py).

```sh
python -m pytest -q --tb=line -p no:cacheprovider tests/test_policy.py
```

| Phase | Passed | Failed | Time | Log |
|---|---:|---:|---:|---|
| Red | 5 | 12 | 0.08 s | [Failure summary](../evidence/red-summary.txt) |
| Green | 17 | 0 | 0.08 s | [Passing run](../evidence/greenlog.txt) |
| Refactor | 17 | 0 | 0.06 s | [Regression run](../evidence/refactorlog.txt) |

## 1. Red

The tests were written first. Temporary stubs charged zero, allowed borrowing at any balance and passed dates and quantities through unchecked. For example, a reader owing CNY 51 could still borrow, and two copies returned 10 days late incurred CNY 0 instead of the expected CNY 20.

## 2. Green

Borrowing now pauses when debt exceeds CNY 50. Late fees are calculated and capped per copy. After adding integer quantity checks and ISO date parsing, all 17 tests passed.

## 3. Refactor

The daily rate, per-copy cap, debt threshold and loan duration were moved into named constants. All 17 tests passed again.

## Scope of evidence

The project contains the final implementation and tests. Each log preserves the local test output followed by a separate explanatory note. These logs do not establish three separate Git commits.
