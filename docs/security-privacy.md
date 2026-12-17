# Security and privacy | W07
The machine owner may provision staff with the local CLI. Ordinary users operate through the loopback web service. A database owner has direct file access. This boundary is appropriate for a classroom demonstration.

| Threat | Control | Residual risk |
|---|---|---|
| Reader sees another account | Server picks identity from the session | Shared browser left signed in |
| Public registration grants staff | Role assigned by server, staff only via CLI | Machine owner is trusted |
| Password disclosure | PBKDF2-HMAC-SHA256, 600000 rounds, random 16-byte salt | Demo password intentionally shared |
| SQL or markup in fields | Bound parameters, textContent and CSP | Imported text can still mislead |
| Cross-site requests | SameSite Strict, JSON plus custom header, no CORS grant | Local host needs hardening for public use |
| Reading-interest logs | No request-line logging, no-store responses | GET requests remain visible to local tooling |
| Duplicate return | Owner, quantity and open-state checks in one write transaction | Lost replies require an account refresh |

Identity is verified at login. Each restricted action checks the stored role. Sign out before switching users. The synthetic database stores loans and notices. A real deployment needs deletion periods, secure transport, rate limits, audit and campus access review.
