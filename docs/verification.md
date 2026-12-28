# AccessCatalog v2 verification

The final report and report/validation record the supplied v2 build's local checks.
All catalog data and accounts are synthetic. Measurements depend on the device and workload.
The earlier [Week 10 verification](verification-w10.md) is retained.

| Check | Observed result | Evidence |
|---|---|---|
| Python regression | 41 tests and 4 subtests passed | [pytest](../report/validation/pytest.txt) |
| Keyboard and bilingual behavior | Selected recovery, focus, Chinese search and circulation paths passed | [Windows rerun](../report/validation/browser.txt) |
| Automated accessibility | Five selected states returned no axe violations | [Supplied regression](../evidence/g6-accessibility.md) |
| Model safety | 24 transitions preserved the specified invariants | [Model run](../report/validation/model.txt) |
| Unique-hit search | Median 8.96 ms, p95 9.56 ms | [Samples](../report/validation/measure.json) |
| 500 matches | Median 11.24 ms, p95 11.82 ms | Same samples |
| 10,000 matches | Median 48.91 ms, p95 53.60 ms | Same samples |
| Independent user acceptance | No participant outcomes supplied | [20-task protocol](acceptance.md) |

Each workload uses 10 warmups and 100 timed search-service calls over 10,000 synthetic
titles. Timings include loading and sorting records and exclude HTTP and browser rendering.
Broad searches display up to 50 records. The archived 8.15 ms result belongs to Week 10.
The Windows rerun and supplied macOS regression are distinct runs.

These checks do not establish WCAG conformance, participant approval, hosted CI success
or an existing release tag.
