"""Account and circulation operations. Each state change owns its SQLite transaction."""

from contextlib import contextmanager
from datetime import date, timedelta
import hashlib
import hmac
import re
import secrets
import sqlite3

from catalog import CatalogError
from policy import LOAN_DAYS, blocked, fine, quantity, valid_day


class Denied(CatalogError):
    pass


def digest(password, salt):
    if not isinstance(password, str) or not 8 <= len(password) <= 128:
        raise CatalogError("Use a password of 8 to 128 characters.")
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


class Desk:
    def __init__(self, catalog, today=date.today):
        self.catalog, self.today = catalog, today

    @contextmanager
    def transaction(self):
        with self.catalog._connect() as db, db:
            db.execute("BEGIN IMMEDIATE")
            yield db

    def register(self, name, password, *, staff=False):
        if not isinstance(name, str) or not re.fullmatch(r"[a-zA-Z0-9_-]{3,32}", name):
            raise CatalogError(
                "Choose 3 to 32 letters, digits, underscores or hyphens."
            )
        salt = secrets.token_bytes(16)
        hashed = digest(password, salt)
        with self.transaction() as db:
            try:
                db.execute(
                    "INSERT INTO users(name,role,salt,digest) VALUES (?,?,?,?)",
                    (name, "librarian" if staff else "patron", salt, hashed),
                )
            except sqlite3.IntegrityError as exc:
                raise CatalogError(
                    "Name already registered. Sign in or choose another name."
                ) from exc

    def login(self, name, password):
        with self.catalog._connect() as db:
            row = db.execute(
                "SELECT salt,digest FROM users WHERE name=?", (name,)
            ).fetchone()
        key = digest(password, row["salt"] if row else bytes(16))
        if not row or not hmac.compare_digest(key, row["digest"]):
            raise Denied("Sign-in failed. Check the account name and password.")
        return name

    @staticmethod
    def user(db, name, role=None):
        row = db.execute(
            "SELECT name,role,balance FROM users WHERE name=?", (name,)
        ).fetchone()
        if not row or (role and row["role"] != role):
            raise Denied(f"Sign in with a {role or 'registered'} account to continue.")
        return dict(row)

    @staticmethod
    def stock(db, book):
        row = db.execute(
            "SELECT available_copies FROM records WHERE id=?", (book,)
        ).fetchone()
        if not row:
            raise CatalogError("Unknown book. Search for another title.")
        return row[0]

    def borrow(self, name, book, qty=1):
        n = quantity(qty)
        with self.transaction() as db:
            patron = self.user(db, name, "patron")
            if blocked(patron["balance"]):
                raise CatalogError(
                    f"Borrowing paused. Balance CNY {patron['balance']} exceeds 50. Ask the desk to settle it."
                )
            if db.execute(
                "SELECT 1 FROM holds WHERE user=? AND book=? AND ready=0", (name, book)
            ).fetchone():
                raise CatalogError(
                    "Your hold is waiting. Check your account for a pickup notice."
                )
            reserved = db.execute(
                "SELECT COUNT(*) FROM holds WHERE book=? AND ready=1 AND user<>?",
                (book, name),
            ).fetchone()[0]
            if self.stock(db, book) - reserved < n:
                raise CatalogError(
                    "Too few unreserved copies. Reduce the quantity or place a hold."
                )
            today = self.today()
            due = today + timedelta(days=LOAN_DAYS)
            db.execute(
                "UPDATE records SET available_copies=available_copies-? WHERE id=?",
                (n, book),
            )
            db.execute("DELETE FROM holds WHERE user=? AND book=?", (name, book))
            loan = db.execute(
                "INSERT INTO loans(user,book,qty,issued,due) VALUES(?,?,?,?,?)",
                (name, book, n, today.isoformat(), due.isoformat()),
            )
            return f"Loan {loan.lastrowid} recorded. Return {n} by {due}."

    def hold(self, name, book):
        with self.transaction() as db:
            self.user(db, name, "patron")
            count = db.execute(
                "SELECT COUNT(*) FROM holds WHERE book=? AND ready=1", (book,)
            ).fetchone()[0]
            if self.stock(db, book) > count:
                raise CatalogError("An unreserved copy is available. Choose Borrow.")
            try:
                db.execute("INSERT INTO holds(user,book) VALUES(?,?)", (name, book))
            except sqlite3.IntegrityError as exc:
                raise CatalogError(
                    "Already queued. Check your account for updates."
                ) from exc
            return "Hold placed. Check your account for a pickup notice."

    @staticmethod
    def allocate(db, book, n):
        waiting = db.execute(
            "SELECT id,user FROM holds WHERE book=? AND ready=0 ORDER BY id LIMIT ?",
            (book, n),
        ).fetchall()
        for item in waiting:
            db.execute("UPDATE holds SET ready=1 WHERE id=?", (item["id"],))
            db.execute(
                "INSERT INTO notices(user,message) VALUES(?,?)",
                (
                    item["user"],
                    f"{book} became ready for pickup. Check active holds before collecting.",
                ),
            )

    def cancel(self, name, book):
        with self.transaction() as db:
            self.user(db, name, "patron")
            row = db.execute(
                "SELECT ready FROM holds WHERE user=? AND book=?", (name, book)
            ).fetchone()
            if not row:
                raise CatalogError("Hold already closed. Refresh your account.")
            db.execute("DELETE FROM holds WHERE user=? AND book=?", (name, book))
            if row[0]:
                self.allocate(db, book, 1)
            return "Hold cancelled."

    def give_back(self, name, loan_id, qty):
        n = quantity(qty)
        if type(loan_id) is not int or loan_id < 1 or loan_id >= 2**63:
            raise CatalogError("Choose an active loan number.")
        with self.transaction() as db:
            self.user(db, name, "patron")
            loan = db.execute(
                "SELECT * FROM loans WHERE id=? AND user=? AND returned IS NULL",
                (loan_id, name),
            ).fetchone()
            if not loan or loan["qty"] != n:
                raise CatalogError(
                    "Check My loans. Return the full quantity of one active loan."
                )
            today = self.today()
            if today < valid_day(loan["issued"]):
                raise CatalogError(
                    "Return precedes issue. Ask staff to check the system clock."
                )
            fee = fine(valid_day(loan["due"]), today, n)
            db.execute(
                "UPDATE loans SET returned=?, charge=? WHERE id=?",
                (today.isoformat(), fee, loan_id),
            )
            db.execute("UPDATE users SET balance=balance+? WHERE name=?", (fee, name))
            db.execute(
                "UPDATE records SET available_copies=available_copies+? WHERE id=?",
                (n, loan["book"]),
            )
            self.allocate(db, loan["book"], n)
            return f"Returned {n}. Late fee CNY {fee}."

    def settle(self, staff, patron):
        with self.transaction() as db:
            self.user(db, staff, "librarian")
            amount = self.user(db, patron, "patron")["balance"]
            db.execute("UPDATE users SET balance=0 WHERE name=?", (patron,))
            return f"Recorded desk settlement for {patron}, CNY {amount}."

    def account(self, name):
        with self.catalog._connect() as db:
            db.execute("BEGIN")
            info = self.user(db, name)

            def rows(sql, *args):
                return [dict(row) for row in db.execute(sql, args)]

            if info["role"] == "librarian":
                info["overdue"] = rows(
                    "SELECT id,user,book,qty,due FROM loans WHERE returned IS NULL AND due<? ORDER BY due,id",
                    self.today().isoformat(),
                )
                info["balances"] = rows(
                    "SELECT name,balance FROM users WHERE balance>0 ORDER BY name"
                )
                info["queue"] = rows(
                    "SELECT book, COUNT(*) AS requests, SUM(ready) AS ready FROM holds GROUP BY book"
                )
            else:
                info["loans"] = rows(
                    "SELECT id,book,qty,due FROM loans WHERE user=? AND returned IS NULL ORDER BY due,id",
                    name,
                )
                info["holds"] = rows(
                    "SELECT book,ready FROM holds WHERE user=? ORDER BY id", name
                )
                info["notices"] = rows(
                    "SELECT message FROM notices WHERE user=? ORDER BY id DESC LIMIT 10",
                    name,
                )
            return info
