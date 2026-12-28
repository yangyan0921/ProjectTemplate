# G6 non-functional requirements verification

[Acceptance checklist](acceptance.md) · [TDD transcript](TDD-TRANSCRIPT.md)

**Verification date**　17 December 2026

**Test environment**　Windows 11, AMD64 family 25 model 80, Python 3.14.6, pytest 9.0.3, Ruff 0.15.1, Chrome 158.0.8127.108

All data were synthetic. The table preserves the measurements from this run. See the [26 December accessibility regression log](../evidence/g6-accessibility.md) for later checks.

| ID | Measure and threshold | Observation | Decision |
|---|---|---|---|
| NFR-P1 | 10,000 titles, 10 warmups, 100 single-hit searches, P95 ≤ 2 s | Service median 7.57 ms, P95 8.15 ms, maximum 8.41 ms | Passed for this workload |
| NFR-A1 | All actions are keyboard operable | Keyboard checks covered opening the second result, going back, triggering a debt block, settling it, collecting a hold and returning a book | Sample paths passed, full traversal pending |
| NFR-A2 | Labels, status and recovery instructions are available in text independently of colour | Blank input, 121 characters and zero hits produced distinct messages. The account area had no horizontal overflow at a 320 px viewport width. | Automation passed, human review with assistive technology pending |
| NFR-U1 | Complete at least 19 of the [20 participant tasks](acceptance.md) | No participant sessions conducted | Unmeasured |
| NFR-R1 | Failed imports and returns roll back completely | Both simulated failures triggered rollbacks | Passed for tested cases |
| NFR-D1 | Avoid logging queries and account requests | The handler suppresses request logs and the browser accesses a local service | Source reviewed |

Each performance sample timed one local search service call. Browser rendering, queries matching many records and sustained load were outside the experiment.

## Evidence from this run

- [40 tests and 4 subtests passed](../evidence/testslog.txt)
- [Chrome keyboard checks](../evidence/browserlog.txt)
- [Search timings](../evidence/benchout.json)
- [Finite-state model check](../evidence/modellog.txt)

Both Ruff and `node --check web/app.js` passed.
