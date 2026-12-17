import json
from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from pathlib import Path
import sqlite3
import pytest
from circulation import Desk, Denied
from catalog import Catalog, CatalogError

START = date(2026, 10, 1)
SAMPLE = Path(__file__).resolve().parents[1] / "data/sample_catalog.json"


@pytest.fixture(scope="module")
def seed(tmp_path_factory):
    db = Catalog(tmp_path_factory.mktemp("base") / "initial.db")
    db.import_json(SAMPLE)
    desk = Desk(db)
    for name in ("mei", "jun", "sam", "staff"):
        desk.register(name, "test-only", staff=name == "staff")
    return Path(db.path).read_bytes()


@pytest.fixture
def desk(seed, tmp_path):
    path = tmp_path / "working.db"
    path.write_bytes(seed)
    return Desk(Catalog(path), lambda: START)


def test_password_and_roles(desk):
    assert desk.login("mei", "test-only") == "mei"
    with pytest.raises(Denied):
        desk.login("mei", "wrong-password")
    with pytest.raises(Denied):
        desk.settle("jun", "mei")
    with pytest.raises(Denied):
        desk.borrow("staff", "B005")
    assert "overdue" not in desk.account("mei")


def test_blocked_no_change_then_payment(desk):
    desk.borrow("mei", "B001", 2)
    desk.today = lambda: START + timedelta(days=45)
    assert desk.account("staff")["overdue"][0]["qty"] == 2
    desk.give_back("mei", 1, 2)
    before = desk.account("mei")
    assert before["balance"] == 62
    with pytest.raises(CatalogError, match="paused"):
        desk.borrow("mei", "B005")
    assert desk.account("mei") == before
    assert desk.catalog.get("B005").available_copies == 1
    desk.settle("staff", "mei")
    desk.borrow("mei", "B005")
    assert desk.catalog.get("B005").available_copies == 0


def test_exact_limit_still_allowed(desk):
    desk.borrow("mei", "B005")
    desk.today = lambda: START + timedelta(days=100)
    desk.give_back("mei", 1, 1)
    assert desk.account("mei")["balance"] == 50
    desk.borrow("mei", "B005")


def test_dates_ownership_and_replay(desk):
    desk.borrow("jun", "B005")
    assert desk.account("jun")["loans"][0]["due"] == "2026-10-15"
    with pytest.raises(CatalogError):
        desk.give_back("mei", 1, 1)
    with pytest.raises(CatalogError):
        desk.give_back("jun", 1, 2)
    desk.today = lambda: START - timedelta(days=1)
    with pytest.raises(CatalogError, match="precedes"):
        desk.give_back("jun", 1, 1)
    desk.today = lambda: START
    desk.give_back("jun", 1, 1)
    with pytest.raises(CatalogError):
        desk.give_back("jun", 1, 1)
    assert desk.catalog.get("B005").available_copies == 1


def test_fifo_and_cancel(desk):
    desk.borrow("jun", "B005")
    desk.hold("mei", "B005")
    desk.hold("sam", "B005")
    with pytest.raises(CatalogError):
        desk.hold("mei", "B005")
    desk.give_back("jun", 1, 1)
    assert desk.account("mei")["holds"][0]["ready"] == 1
    assert len(desk.account("mei")["notices"]) == 1
    assert desk.account("sam")["notices"] == []
    assert (
        desk.catalog.get("B005").availability
        == "0 available of 1 total, 1 held for pickup"
    )
    with pytest.raises(CatalogError):
        desk.borrow("jun", "B005")
    desk.cancel("mei", "B005")
    assert desk.account("sam")["holds"][0]["ready"] == 1
    desk.borrow("sam", "B005")
    assert not desk.account("sam")["holds"]


def test_concurrent_last_copy(desk):
    def attempt(who):
        try:
            desk.borrow(who, "B005")
            return True
        except CatalogError:
            return False

    with ThreadPoolExecutor(2) as pool:
        assert sum(pool.map(attempt, ["mei", "jun"])) == 1
    assert desk.catalog.get("B005").available_copies == 0


def test_rollback_after_first_write(desk, tmp_path):
    desk.borrow("jun", "B005")
    data = json.loads(SAMPLE.read_text())
    data[0]["title"] = "Should roll back"
    path = tmp_path / "batch.json"
    path.write_text(json.dumps(data))
    with pytest.raises(CatalogError, match="Row 5"):
        desk.catalog.import_json(path)
    assert desk.catalog.get("B001").title == "Accessible Design"
    assert desk.catalog.get("B005").available_copies == 0


def test_fault_during_return(desk):
    desk.borrow("jun", "B005")
    desk.hold("mei", "B005")
    with desk.catalog._connect() as db:
        db.execute(
            "CREATE TRIGGER abort_notice BEFORE INSERT ON notices BEGIN SELECT RAISE(ABORT,'test'); END"
        )
    with pytest.raises(sqlite3.IntegrityError):
        desk.give_back("jun", 1, 1)
    assert len(desk.account("jun")["loans"]) == 1
    assert desk.catalog.get("B005").available_copies == 0
    assert not desk.account("mei")["holds"][0]["ready"]


def test_order_and_literal_search(desk):
    assert [r.id for r in desk.catalog.search("computing")[0]] == ["B005", "B002"]
    assert desk.catalog.search("%") == ([], 0)
