# G6 acceptance results | 17 December 2026
Windows 11, AMD64 family 25 model 80, Python 3.14.6, pytest 9.0.3, Ruff 0.15.1 and Chrome 158.0.8127.108. All data were synthetic.

| ID | Measure and threshold | Observation | Decision |
|---|---|---|---|
| NFR-P1 | 10,000 titles, 10 warmups, 100 single-hit searches, p95 <= 2 s | Service median 7.57 ms, rank 95 at 8.15 ms, max 8.41 ms | Pass for this workload |
| NFR-A1 | All actions keyboard operable | Browser traversed second result, back, debt block, payment, hold pickup and return | Sample paths pass, full traversal pending |
| NFR-A2 | Labels, status and recovery text, independent of colour | Blank, 121 characters and zero hits produced distinct text. 320px account had no horizontal overflow | Automation passed, assistive review pending |
| NFR-U1 | At least 19/20 participant tasks completed | No participant sessions | Unmeasured |
| NFR-R1 | No partial import or return | Two injected rejection paths rolled back | Pass for tested cases |
| NFR-D1 | Avoid query and account request logging | Handler suppresses request logs, browser remains local | Source reviewed |

[40 pytest cases plus four subtests](../evidence/testslog.txt), [Chrome keyboard run](../evidence/browserlog.txt), [timings](../evidence/benchout.json), [finite model](../evidence/modellog.txt). Ruff and node --check web/app.js passed. The benchmark uses a single local service call per sample. Browser paint time, high fan-out queries and sustained load were outside the timing experiment.
