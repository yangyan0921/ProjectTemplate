"""Command line setup, authorized catalog import, and web server launcher."""

from __future__ import annotations

import argparse
import getpass
from circulation import Desk
from datetime import date, timedelta
from pathlib import Path

from catalog import Catalog, CatalogError
from server import serve


BASE = Path(__file__).resolve().parent


def main(argv=None):
    parser = argparse.ArgumentParser(description="G6 accessibility-first catalog")
    parser.add_argument("--db", default=str(BASE / "catalog.sqlite3"))
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("init", help="load synthetic demo records")
    sub.add_parser("staff", help="provision a librarian as the local database owner")
    sub.add_parser("demo", help="create an isolated synthetic demonstration database")
    importer = sub.add_parser("import", help="authorized atomic JSON import")
    importer.add_argument("path")
    serving = sub.add_parser("serve", help="start the local web UI")
    serving.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    if args.command == "demo":
        if Path(args.db).exists():
            raise SystemExit("Choose a new database path for the demo.")
        catalog = Catalog(args.db)
        catalog.import_json(BASE / "data" / "sample_catalog.json")
        desk = Desk(catalog, lambda: date.today() - timedelta(days=45))
        for name in ("reader", "mei", "jun", "desk"):
            desk.register(name, "CatalogDemo!", staff=name == "desk")
        desk.borrow("reader", "B001", 2)
        desk.borrow("jun", "B005", 1)
        desk.hold("mei", "B005")
        print(
            "Training accounts: reader, mei, jun, desk. Shared demo password: CatalogDemo!"
        )
        return
    catalog = Catalog(args.db)
    desk = Desk(catalog)
    if args.command == "init":
        with catalog._connect() as db:
            if db.execute("SELECT 1 FROM records LIMIT 1").fetchone():
                raise SystemExit(
                    "Catalog already populated. Use import to make changes."
                )
        print(
            f"Loaded {catalog.import_json(BASE / 'data' / 'sample_catalog.json')} synthetic records."
        )
    elif args.command == "staff":
        desk.register(
            input("New staff name: "), getpass.getpass("New password: "), staff=True
        )
        print("Librarian created.")
    elif args.command == "import":
        name = desk.login(input("Staff name: "), getpass.getpass("Password: "))
        if desk.account(name)["role"] != "librarian":
            raise SystemExit("Import requires a librarian.")
        try:
            print(f"Imported {catalog.import_json(args.path)} records.")
        except (CatalogError, ValueError) as exc:
            raise SystemExit(f"Import refused: {exc}") from exc
    else:
        serve(catalog, port=args.port)


if __name__ == "__main__":
    try:
        main()
    except (CatalogError, OSError) as exc:
        raise SystemExit(str(exc)) from exc
