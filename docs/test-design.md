# Test design | W08
Run python -m pytest -q at project root. Test database files are isolated. Test policies independently, then check database transitions and a local HTTP session. Browser coverage is separate.

| Class | Input | Oracle |
|---|---|---|
| Early / on time | -1 / 0 days | CNY 0 |
| Typical | 10 days × 2 | CNY 20 |
| Cap | 80 days × 2 | CNY 100 |
| Boundary | Balance 49 / 50 / 51 | Permit / permit / block with stock |
| Invalid | true, 0, -1, 1.5, 4 or text | Reject before mutation |
| Last copy | Two simultaneous requests | Exactly one succeeds |
| Fault | Abort notice insertion | Loan, queue and stock all unchanged |

The test_blocked_no_change_then_payment path returns two copies 31 days late. It checks that the rejected attempt preserves the account and stock. A staff settlement then permits checkout. See [TDD](TDD-TRANSCRIPT.md) and [results](verification.md).
