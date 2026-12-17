# Requirements model | W04
Discovery maps to field search and correction (US-01/02). Circulation maps to timed loans and FIFO allocation (US-03/04). Operations maps to staff reports and settlement (US-05).

| Class or component | Responsibility | Collaborators |
|---|---|---|
| Record | Present title and free versus reserved stock | Catalog, app.js |
| Catalog | Validate imports and rank results | SQLite, Desk |
| Desk | Authenticate, enforce roles, own transactions | policy, Catalog |
| Handler | Map sessions and payloads to operations | Desk, browser |

```mermaid
stateDiagram-v2
  [*] --> Free
  Free --> Loaned: eligible checkout
  Loaned --> Free: return without waiter
  Loaned --> Reserved: return with waiter
  Reserved --> Loaned: queue owner collects
  Reserved --> Reserved: cancellation with successor
  Reserved --> Free: last claimant cancels
```

The drawing models one unit of stock. The database tracks quantities per title. A ready hold claims one shelf copy. A reader has at most one hold per title. Returning a loan closes the entire row. On errors the database rolls back. A search neither changes loans nor clears an account balance.

## Feature list and traceability

| Feature | Requirement and story | Check |
|---|---|---|
| F1 Find a title | FR-01 to FR-03, US-01 | Search accessibility and open the second record |
| F2 Recover by keyboard | FR-04 to FR-06, US-02 | Correct empty input and restore focus on Back |
| F3 Maintain stock | FR-07, staff | Reject an import touching an active loan |
| F4 Issue and return | FR-08 and FR-09, US-03 | Register, borrow and check the 14-day due date |
| F5 Reserve a copy | FR-10, US-04 | Return B005 and allow only the first waiter to collect |
| F6 Settle debt | FR-11, US-05 | Refuse at CNY 62 and allow retry after settlement |
