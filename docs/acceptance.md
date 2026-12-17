# G6 formal acceptance checklist

Automated checks have run. The participant tasks below remain **unmeasured**.

| Task IDs | Task | Completion criterion |
|---|---|---|
| T01–T04 | Find a known record by partial title, author, subject, and ISBN | Correct record and result count are shown |
| T05–T08 | Repeat with mixed case and surrounding whitespace | Same records are shown |
| T09–T12 | Open a result and read author, ISBN, year, and availability | Details are correct and understandable |
| T13–T15 | Enter no-match queries and revise them | Distinct no-result guidance. Query can be edited |
| T16–T17 | Submit empty and overlong queries | Clear, actionable validation message |
| T18 | Return from detail view | Previous result list remains available |
| T19 | Navigate the complete journey by keyboard only | No pointer use or keyboard trap |
| T20 | Use a screen reader to find and open a record | Status and details are announced coherently |

For each task, record participant ID (pseudonymous), device, browser, assistive-technology version, start/end time, completion, observed issue, and defect ID. At least 19 of 20 tasks must pass for NFR-U1. The denominator is tasks, not people. Report participant count separately.

## Automated evidence available

- `python -m pytest -q` covers query matching, errors, import integrity, API payloads, and static accessibility hooks.
- `python benchmark.py` measures 100 warmed queries over 10,000 synthetic records.
- The checks above do not establish WCAG conformance or screen-reader usability.
