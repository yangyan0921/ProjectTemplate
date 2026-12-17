# Software requirements | W03
Mei navigates by keyboard and screen reader. Jun uses magnification and needs clear focus and short error text. Both are design personas. A librarian needs aggregate circulation information, while a patron expects private loans. Separate role views resolve the conflict.

| ID | Required behaviour | Acceptance example |
|---|---|---|
| FR-01 | Search title, author, subject or ISBN | Trim, normalize NFKC and case-fold input |
| FR-02 | Stable text results | Exact title, prefix, then other matches, ties by normalized title and ID |
| FR-03 | Read a record | B002 shows zero of two free |
| FR-04 | Distinguish validation, empty result, missing record and failure | 400, 200, 404 and 503 respectively, with recovery text |
| FR-05 | Support keyboard navigation | Back restores the selected button |
| FR-06 | Report counts and changes in text | Polite status and quantity, including held copies |
| FR-07 | Staff import and update | A bad row rolls back the batch |
| FR-08 | Patron registration and role separation | Public registration always creates a patron |
| FR-09 | Borrow and return | Reject debt above CNY 50, accept 50 subject to stock, charge overdue returns once |
| FR-10 | Queue holds and notify | Oldest waiter receives the first available copy |
| FR-11 | Staff reports and settlement | Staff see overdue loans, amounts due and hold totals |

## Appendix A. Must-have user stories
1. US-01. As Mei I need a count before I traverse results. Searching accessibility yields two hits.
2. US-02. As Jun I want to fix mistakes. Blank input tells me what to enter and returns focus to search.
3. US-03. As a patron I want a predictable loan. Borrow B005 today and see a due date 14 days later.
4. US-04. As a waiting patron I want my place protected. After a return another reader cannot take my reserved copy.
5. US-05. As a librarian I need to resolve blocks. After recording full settlement I see the balance disappear and the reader can retry.

All eleven requirements are Must. Subject filters are Should. Spelling suggestions are Could. External payments and campus SSO are out of scope. The [NFR matrix](verification.md) specifies quality targets and evidence.
