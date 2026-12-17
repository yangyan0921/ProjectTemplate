# Local architecture | W06
```mermaid
flowchart LR
    A[Keyboard and browser] --> B[Local HTTP handler]
    B --> C[Catalog]
    B --> D[Desk]
    E[Staff CLI] --> C
    E --> D
    D --> F[Fine policy]
    D --> G[(SQLite)]
    C --> G
```

GET /api/search and /api/records/{id} expose public data. POST /api/desk handles sessions, self-service, reports and settlement. A separate CLI imports titles. Sessions last 30 minutes. The command line and server use the same database file.

A single local process permits a transaction to cover multiple tables. Splitting stock and holds across services would add consistency and deployment costs. Measure search p95 under a fixed workload and test integrity with two simultaneous requests for one copy. SQLite serializes writes. Test broad queries and concurrent readers before expanding beyond this demo.
