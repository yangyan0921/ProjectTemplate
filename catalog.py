"""Accessible campus catalog domain and SQLite repository (standard library only)."""

from __future__ import annotations

from dataclasses import asdict, dataclass
from contextlib import contextmanager
from pathlib import Path
import json
import sqlite3
import unicodedata


# Alternate labels for the demo catalog. The original bibliographic fields
# remain available to API clients and to readers searching in English.
TITLES_ZH = {
    "Accessible Design": "无障碍设计",
    "Software Engineering": "软件工程",
    "Human-Computer Interaction": "人机交互",
    "Web Accessibility": "网页无障碍",
    "Database Systems": "数据库系统",
}
SUBJECTS_ZH = {
    "Accessibility": "无障碍",
    "Computing": "计算机科学",
    "Interface design": "界面设计",
}


class CatalogError(ValueError):
    pass


class EmptyQuery(CatalogError):
    pass


class InvalidSelection(CatalogError):
    pass


@dataclass(frozen=True)
class Record:
    id: str
    title: str
    author: str
    subject: str
    isbn: str
    year: int
    total_copies: int
    available_copies: int
    reserved: int = 0

    @property
    def availability(self) -> str:
        available = self.available_copies - self.reserved
        label = f"{available} available of {self.total_copies} total"
        return label + (f", {self.reserved} held for pickup" if self.reserved else "")

    def public(self) -> dict:
        return {
            **asdict(self),
            "availability": self.availability,
            "title_zh": TITLES_ZH.get(self.title, self.title),
            "subject_zh": SUBJECTS_ZH.get(self.subject, self.subject),
        }


def normalize(value: str) -> str:
    return unicodedata.normalize("NFKC", value).strip().casefold()


def validated(raw: dict) -> Record:
    required = (
        "id",
        "title",
        "author",
        "subject",
        "isbn",
        "year",
        "total_copies",
        "available_copies",
    )
    if not isinstance(raw, dict) or any(key not in raw for key in required):
        raise CatalogError("Record is missing a required field.")
    for key in required[:5]:
        if not isinstance(raw[key], str) or not raw[key].strip():
            raise CatalogError(f"{key} must be non-empty text.")
    if any(
        not isinstance(raw[key], int) or isinstance(raw[key], bool)
        for key in required[5:]
    ):
        raise CatalogError("year and copy counts must be integers.")
    if not 1400 <= raw["year"] <= 2100:
        raise CatalogError("year is outside the supported range.")
    if (
        not 0 <= raw["total_copies"] <= 1_000_000
        or not 0 <= raw["available_copies"] <= raw["total_copies"]
    ):
        raise CatalogError("copy counts are inconsistent.")
    if any(any(ord(c) < 32 for c in raw[k]) for k in required[:5]):
        raise CatalogError("Remove control characters from text fields.")
    return Record(
        *(raw[key].strip() if key in required[:5] else raw[key] for key in required)
    )


class Catalog:
    def __init__(self, path: str | Path):
        self.path = str(path)
        with self._connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS records (
                id TEXT PRIMARY KEY, title TEXT NOT NULL, author TEXT NOT NULL,
                subject TEXT NOT NULL, isbn TEXT NOT NULL, year INTEGER NOT NULL,
                total_copies INTEGER NOT NULL, available_copies INTEGER NOT NULL,
                search_text TEXT NOT NULL)""")
            db.executescript("""
            CREATE TABLE IF NOT EXISTS users(
              name TEXT PRIMARY KEY, role TEXT CHECK(role IN ('patron','librarian')),
              salt BLOB NOT NULL, digest BLOB NOT NULL, balance INTEGER DEFAULT 0 CHECK(balance>=0));
            CREATE TABLE IF NOT EXISTS loans(
              id INTEGER PRIMARY KEY, user TEXT REFERENCES users(name), book TEXT REFERENCES records(id),
              qty INTEGER CHECK(qty BETWEEN 1 AND 3), issued TEXT, due TEXT, returned TEXT, charge INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS holds(
              id INTEGER PRIMARY KEY, user TEXT REFERENCES users(name), book TEXT REFERENCES records(id),
              ready INTEGER DEFAULT 0, UNIQUE(user,book));
            CREATE TABLE IF NOT EXISTS notices(
              id INTEGER PRIMARY KEY, user TEXT REFERENCES users(name), message TEXT);
            """)
            db.commit()

    @contextmanager
    def _connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            yield db
        finally:
            db.close()

    def import_json(self, path: str | Path) -> int:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(data, list):
            raise CatalogError("Import file must contain a JSON array.")
        records = []
        seen = set()
        for number, item in enumerate(data, 1):
            try:
                record = validated(item)
            except CatalogError as exc:
                raise CatalogError(f"Row {number}: {exc}") from exc
            if record.id in seen:
                raise CatalogError(f"Row {number}: duplicate ID {record.id}.")
            seen.add(record.id)
            records.append(record)
        with self._connect() as db:
            try:
                db.execute("BEGIN IMMEDIATE")
                for number, record in enumerate(records, 1):
                    if db.execute(
                        "SELECT 1 FROM loans WHERE book=? AND returned IS NULL UNION ALL SELECT 1 FROM holds WHERE book=?",
                        (record.id, record.id),
                    ).fetchone():
                        raise CatalogError(
                            f"Row {number}: active loans or holds. Finish circulation before updating this title."
                        )
                    searchable = normalize(
                        "\x1f".join(
                            (record.title, record.author, record.subject, record.isbn)
                        )
                    )
                    db.execute(
                        """INSERT INTO records VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        ON CONFLICT(id) DO UPDATE SET title=excluded.title,
                        author=excluded.author, subject=excluded.subject, isbn=excluded.isbn,
                        year=excluded.year, total_copies=excluded.total_copies,
                        available_copies=excluded.available_copies,
                        search_text=excluded.search_text""",
                        (
                            record.id,
                            record.title,
                            record.author,
                            record.subject,
                            record.isbn,
                            record.year,
                            record.total_copies,
                            record.available_copies,
                            searchable,
                        ),
                    )
                db.commit()
            except Exception:
                db.rollback()
                raise
        return len(records)

    def search(self, query: str, limit: int = 50) -> tuple[list[Record], int]:
        if not isinstance(query, str):
            raise CatalogError("Query must be text.")
        q = normalize(query)
        if not q:
            raise EmptyQuery("Enter a title, author, subject, or ISBN.")
        if len(q) > 120:
            raise CatalogError("Query is too long; use 120 characters or fewer.")
        # Include translated matches even in databases imported before localization.
        clauses = ["instr(search_text, ?) > 0"]
        params = [q]
        for field, labels in (("title", TITLES_ZH), ("subject", SUBJECTS_ZH)):
            for original, translated in labels.items():
                if q in translated:
                    clauses.append(f"{field} = ?")
                    params.append(original)
        with self._connect() as db:
            rows = db.execute(
                "SELECT id,title,author,subject,isbn,year,total_copies,available_copies,(SELECT count(*) FROM holds h WHERE h.book=records.id AND ready=1) FROM records WHERE "
                + " OR ".join(clauses),
                params,
            ).fetchall()
        results = [Record(*row) for row in rows]

        def order(record: Record):
            title = normalize(record.title)
            translated = TITLES_ZH.get(record.title, "")
            score = 1
            if q in (title, translated):
                score = 3
            elif title.startswith(q) or translated.startswith(q):
                score = 2
            return (-score, title, record.id)

        results.sort(key=order)
        return results[:limit], len(results)

    def get(self, record_id: str) -> Record:
        with self._connect() as db:
            row = db.execute(
                "SELECT id,title,author,subject,isbn,year,total_copies,available_copies,(SELECT count(*) FROM holds h WHERE h.book=records.id AND ready=1) FROM records WHERE id=?",
                (record_id,),
            ).fetchone()
        if row is None:
            raise InvalidSelection(
                "Record not found. Return to results and select another record."
            )
        return Record(*row)
