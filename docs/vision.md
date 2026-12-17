# AccessCatalog — Product Vision

**Group G6 · Accessibility-First Catalog · Week 1 · Sommerville, Chapter 1**

## Vision statement

BJUT students who use a keyboard or screen reader should be able to find and borrow a library book independently.
AccessCatalog lets readers search by title, author, subject or ISBN and tells them in words how many copies they can borrow.
When a reader returns from a book's details, keyboard focus goes back to the result they chose so they can continue comparing titles.
If every copy is on loan or reserved, the reader can join a queue and receive a pickup notice when a copy becomes available.
If a search fails or borrowing is blocked, the interface explains what happened and what the reader can do next.

## A reader's journey

Mei is a student who navigates by keyboard. She searches for `accessibility` and finds two titles. She opens the second result, *Web Accessibility*, checks its availability and returns to the list. Focus should be on the second result so that she can reopen it with Enter.

Suppose Mei has CNY 62 in unpaid fines. A generic error leaves her guessing whether the book is unavailable. The message she needs is “Borrowing paused. Balance CNY 62 exceeds 50. Ask the desk to settle it.” After a librarian records the settlement, Mei can retry the loan. She can still return books while borrowing is paused.

## Product scope

G6 shares the core campus circulation functions of G1. Readers can register, search, borrow, return and place holds. Librarians can maintain title records, review overdue loans and record settlements. A separate policy module calculates fines and blocks new loans when the balance exceeds CNY 50. A balance of exactly CNY 50 passes this check.

G6 focuses on the experience of finding a book and recovering from an error. The project excludes course reserve lists (G2), inter-library shipping (G3), equipment deposits (G4), digital licence seats (G5) and a dedicated staff analytics and compliance console (G7). The local demonstration uses synthetic records, in-app notices and simulated settlements.

## How we will judge success

| Reader need | Acceptance measure |
|---|---|
| Find a title quickly | The 95th percentile of search service time is at most 2 seconds across 100 single-hit queries on 10,000 synthetic titles after 10 warmup queries. |
| Keep one's place | Using only the keyboard, open the second search result and return. Focus must land on the same result, with the query and order preserved. |
| Understand status without colour | Show the result count, available copies and borrowing restrictions in text. |
| Recover from an error | Blank input prompts for a search term. An overlong query states the 120-character limit. A valid query with no matches offers a way to revise it. |
| Work independently | At least 19 of the 20 tasks in the [participant protocol](acceptance.md) should be completed independently. Human testing is pending. |

## Evidence and follow-up

The [requirements and user stories](srs.md) connect these goals to specific actions. The [acceptance results](verification.md) separate automated findings from human checks still to be run. The [TDD transcript](TDD-TRANSCRIPT.md) records how the team tested the fine calculation and borrowing threshold.
