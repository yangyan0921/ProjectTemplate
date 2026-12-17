# Reliable programming | W05
Policy parameters are in policy.py. A new loan lasts 14 calendar days. A full return incurs min(50, max(0, days late)) CNY per copy. A posted balance strictly greater than 50 blocks borrowing, including pickup. It never blocks returns.

| Boundary | Reject | Repair |
|---|---|---|
| Query | Empty or normalized length above 120 | Enter a shorter field value |
| Copies | Boolean, fractional, missing or outside 1 to 3 | Select a whole quantity |
| Return | Wrong user, closed loan or partial quantity | Use the current account's active loan button |
| Calendar | Invalid ISO date or return before issue | Check the server clock |
| Import | Duplicate ID, missing field, inconsistent stock or active circulation | Correct the numbered row or finish the active loan |

Issue and return dates come from the service clock. The test clock is injected. SQL transactions cover inventory, loan, balance and queue effects. In-app notification rows are written in the same transaction. An external mail adapter would need a separate retry queue.
