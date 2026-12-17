# Policy TDD transcript | 17 December 2026
Scope is the independent policy module. Command for each phase was python -m pytest -q --tb=line -p no:cacheprovider tests/test_policy.py.

1. **Red.** The test file was written first. Temporary stubs returned zero charge, allowed every balance and passed raw dates and quantities through. [12 failed and 5 passed](../evidence/red-summary.txt). For instance balance 51 incorrectly passed and two copies ten days late cost zero.
2. **Green.** Introduced the strict comparison, capped per-copy calculation, integer checks and ISO parser. [17 passed](../evidence/greenlog.txt).
3. **Refactor.** Moved the rate, cap, threshold and duration into named constants. [17 passed](../evidence/refactorlog.txt).

The final repository contains the final policy and its tests. The text files capture local test output. They do not represent three historical commits.
