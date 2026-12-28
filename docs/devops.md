# Branching, CI and release | W11

Delivery policy for the v2 package. The workflow is present and local checks passed; hosted CI, branch protection and the release tag require repository verification. See [package checks](../evidence/upload-checks.txt).

Use short feature branches with requirement IDs. Review the diff with a teammate before merging. The checked-in GitHub workflow runs Ruff, pytest and JavaScript syntax checks on push and pull request. Branch protection and hosted runs depend on the team repository. The release includes local evidence only.

| Measure | Numerator or interval | Evidence source |
|---|---|---|
| Release frequency | Successful demo releases per week | Tags with release notes |
| Change lead time | Commit to working release, median | Git and deployment times |
| Change failure rate | Releases needing rollback or immediate fixes divided by releases | Incident and release logs |

No historical series is available. Freeze the core checkout, search and reservation scope for v1.0. Before distribution, repeat the README checks and start a fresh demo. Roll back by restoring the last tested source and a compatible backup of the local database. Keep secrets and live databases out of Git.
