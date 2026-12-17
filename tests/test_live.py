from http.server import ThreadingHTTPServer
from http.cookiejar import CookieJar
import json
from pathlib import Path
from threading import Thread
from urllib.request import build_opener, HTTPCookieProcessor, ProxyHandler, Request
from urllib.error import HTTPError
import pytest
from catalog import Catalog
from server import handler_for
from circulation import Desk


@pytest.fixture
def site(tmp_path):
    db = Catalog(tmp_path / "http.db")
    db.import_json(Path(__file__).resolve().parents[1] / "data/sample_catalog.json")
    Desk(db).register("desk", "training", staff=True)
    with ThreadingHTTPServer(("127.0.0.1", 0), handler_for(db)) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()


def test_live_session(site):
    client = build_opener(ProxyHandler({}), HTTPCookieProcessor(CookieJar()))

    def call(action, status=200, **fields):
        req = Request(
            site + "/api/desk",
            json.dumps(dict(action=action, **fields)).encode(),
            {"Content-Type": "application/json", "X-Catalog": "1"},
        )
        try:
            response = client.open(req, timeout=5)
        except HTTPError as exc:
            response = exc
        with response:
            assert response.code == status
            return json.load(response)

    call("borrow", 403, book="B005", qty=1)
    assert (
        call("register", name="sam", password="training", role="librarian")["account"][
            "role"
        ]
        == "patron"
    )
    call("settle", 403, name="sam")
    call("borrow", 400, book="B005", qty=-1)
    loan = call("borrow", book="B005", qty=1)["account"]["loans"][0]
    assert call("return", qty=1, loan=loan["id"])["account"]["loans"] == []
    call("logout")
    assert call("account")["account"] is None
    assert "overdue" in call("login", name="desk", password="training")["account"]
    with pytest.raises(HTTPError) as err:
        client.open(site + "/api/desk", b"{}", timeout=5)
    assert err.value.code == 403
