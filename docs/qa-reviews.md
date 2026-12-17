# Review log | W07
This is a source and test review of the Week 10 build. No human FTR meeting or approval is recorded. For a team walkthrough, assign a producer, facilitator and recorder before reviewing the issues.

| Finding | Impact | Change and evidence | Status |
|---|---|---|---|
| Q1 Back selected the first result | Lost place for keyboard readers | Save trigger and focus it. Browser check returns to result two | Fixed in automated path |
| Q2 An import could reset loan stock | An active copy could be lent twice | Reject active IDs. test_rollback_after_first_write checks the whole batch | Fixed |
| Q3 Shelf count included pickup allocations | Another reader could see a reserved copy as free | Subtract ready holds in both views. test_fifo_and_cancel checks the label | Fixed |
| Q4 Native length clipping hid the repair action | Overlong queries had no explanation | Send 121 characters and check the guidance in Chrome | Fixed |
| Q5 Actual announcement order is unknown | Screen-reader users may miss status | Execute T20 with an assistive technology user | Open |

The local checks combine pytest, Ruff, the finite model and the keyboard path. Human review and participant trials remain open.
