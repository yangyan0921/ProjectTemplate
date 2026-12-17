# Safety and recovery | W09
For a candidate loan let B be posted debt, S shelf stock, R ready reservations for other people and n requested quantity. The guard requires an authenticated patron, B <= 50, 1 <= n <= 3, no waiting hold for that user and S - R >= n. A failed guard leaves all persistent state unchanged.

The finite model check_model.py uses (balance, stock, open loan), one copy and one patron. Four balances times two legal inventory states times three operations give 24 transitions. An attempt (62,1,0) -> (62,0,1) by borrowing is illegal. Its actual successor is (62,1,0). Payment allows (0,1,0) -> (0,0,1). Every transition preserves stock + loan = 1. The abstraction uses on-time returns and excludes queues and concurrency.

The SQLite integration tests cover additional cases. In particular a notice insertion fault rolls back the return. On a lost response the reader must refresh the account before retrying. A service failure returns 503 with recovery text. A successful search with no matches returns 200. [Executed trace](../evidence/modellog.txt).
