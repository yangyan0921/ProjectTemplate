# G6 accessibility regression results

**26 December 2026** · macOS arm64, Python 3.12.12, pytest 9.2.0, Playwright Core 1.66.1, Chromium 161.0.8219.4 and axe-core 4.14.1. The checks used a temporary demo database. See the [README](../../README.md) for instructions to repeat the run.

| Check | Result |
|---|---|
| Python regression suite | 41 tests and 4 subtests passed. The anyio plugin issued one pytest 10 compatibility warning. |
| Empty search | When the new assertion ran against the earlier version, `aria-invalid` was `null`. After the fix, its value was `true` and focus returned to the search field. |
| Keyboard and focus | Checks passed for the skip link, returning to the second result, Esc, focus restoration after closing settings, Alt+S and Alt+A. Language switching used Playwright’s `selectOption`. |
| Preferences and reflow | At a viewport width of 320 CSS pixels, settings and record details fit without horizontal page scrolling at 200% text size with high contrast and wider spacing. Text size persisted after reload and reset to 100% on request. |
| Error recovery | A keyboard retry succeeded after a simulated network failure on the first search. Messages for empty input, no matches and overlong queries passed their checks. |
| Circulation | Checks passed for blocking borrowing at CNY 62 in debt, retrying after settlement, reducing available copies from four to three, restoring focus on return to the results and collecting a hold. |
| Automated axe scan | The selected WCAG A/AA rules reported no violations in five states. These covered search validation, dark mode settings, high contrast settings, record details at 200% text size and a successful loan. |
| Forced colours | When forced colours and reduced motion were simulated, focus stayed in the details view and the page had no horizontal overflow. |

## Human review still needed

Record participant outcomes for the [20 acceptance tasks](../../docs/acceptance.md). Use VoiceOver to check English and Chinese announcements, repeated status messages, borrowing actions and focus placement. Check readability at 400% browser zoom and with system forced colours. This report covers only the automated scenarios listed above.
