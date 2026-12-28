# G6 formal acceptance checklist

[Verification results](verification.md) · [TDD transcript](TDD-TRANSCRIPT.md)

**Participant testing is pending.** Automated checks are on file. NFR-U1 requires at least 19 of 20 tasks to pass (95%). Report the participant count separately.

## Setup

These examples use the [sample catalog](../data/sample_catalog.json). Check availability before any loans, returns or holds. Record each outcome separately and mark unattempted tasks as pending.

## Tasks and pass criteria

| ID | Task and pass criterion |
|---|---|
| T01 | Search for `Accessible Des`. The only match is *Accessible Design*. |
| T02 | Search by author for `M. Li`. The only match is *Web Accessibility*. |
| T03 | Search by subject for `Computing`. The two matches are *Database Systems* and *Software Engineering*. |
| T04 | Search for ISBN `9780000000003`. The only match is *Human-Computer Interaction*. |
| T05 | Add a space on each side of `aCCESSIBLE dES` and search. Results match T01. |
| T06 | Add a space on each side of `m. LI` and search. Results match T02. |
| T07 | Add a space on each side of `cOMPUTING` and search. Results match T03. |
| T08 | Add a space on each side of `9780000000003` and search. Results match T04. |
| T09 | Open *Web Accessibility* and identify M. Li as the author. |
| T10 | Read ISBN `9780000000004` from the same record. |
| T11 | Identify 2023 as the publication year. |
| T12 | Identify four total copies and four available copies. |
| T13 | Search for `unmatched-xyz`. After the no-results message, change the query to `Accessible Des` and find the book from T01. |
| T14 | Search for `M. Lii`. After the no-results message, correct it to `M. Li` and find the book from T02. |
| T15 | Search for `9780000000099`. After the no-results message, enter the ISBN from T04 and find its record. |
| T16 | Submit an empty search. The message explains what to enter and focus returns to the search field. |
| T17 | Submit 121 copies of the letter `x`. The message gives the 120-character limit and asks the user to remove at least one character. |
| T18 | Search for `accessibility`, open the second result and go back. The list remains and focus returns to the second result. |
| T19 | Use only the keyboard to search, open details, go back and edit the query. Focus stays visible and never gets trapped. |
| T20 | Use a screen reader to find and open a book. The result count, title and availability are announced clearly. |

## Recording template

Copy one row per task. Use participant codes and record the device, browser and assistive technology versions. Summarize participant count and the number of passed, failed and pending tasks.

| Task | Participant code | Device and browser | Assistive technology | Start and end | Outcome | Issue and defect ID |
|---|---|---|---|---|---|---|
| | | | | | Pending | |

## Automated evidence

- `python -m pytest -q` covers search matching, error handling, import integrity, API payloads and static accessibility markup.
- `python benchmark.py` measures 100 searches after warmup on 10,000 synthetic records.

The [verification report](verification.md) describes the scope of automation. Screen-reader usability still needs human evaluation. The available evidence does not establish WCAG conformance.
