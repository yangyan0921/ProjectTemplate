"""Accessible web interface and JSON API."""

from __future__ import annotations

from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlsplit
import json
import secrets
import time
from threading import Lock
from http.cookies import SimpleCookie, CookieError
from circulation import Desk, Denied

from catalog import Catalog, CatalogError, EmptyQuery, InvalidSelection


WEB = Path(__file__).with_name("web")


def handler_for(catalog: Catalog):
    desk = Desk(catalog)
    sessions = {}
    guard = Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            # Query strings may contain private reading interests.
            return

        def send_bytes(self, body: bytes, content_type: str, status: int = 200):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header(
                "Content-Security-Policy",
                "default-src 'self'; script-src 'self'; style-src 'self'; connect-src 'self'; base-uri 'none'; object-src 'none'",
            )
            if getattr(self, "new_cookie", None):
                self.send_header("Set-Cookie", self.new_cookie)
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, value: dict, status: int = 200):
            self.send_bytes(
                json.dumps(value, ensure_ascii=False).encode("utf-8"),
                "application/json; charset=utf-8",
                status,
            )

        def do_POST(self):
            if (
                self.path != "/api/desk"
                or self.headers.get("X-Catalog") != "1"
                or self.headers.get_content_type() != "application/json"
            ):
                self.send_json({"message": "Open the catalog page and try again."}, 403)
                return
            try:
                length = int(self.headers.get("Content-Length", 0))
                if not 0 < length <= 8192:
                    raise CatalogError("Use a shorter request.")
                data = json.loads(self.rfile.read(length))
                if not isinstance(data, dict):
                    raise ValueError()
                action = data.get("action")
                cookie = SimpleCookie(self.headers.get("Cookie", ""))
                token = cookie["sid"].value if "sid" in cookie else ""
                with guard:
                    for key in list(sessions):
                        if sessions[key][1] < time.monotonic():
                            del sessions[key]
                    user = sessions.get(token, (None,))[0]
                message = ""
                name = data.get("name", "")
                book = data.get("book", "")
                if not isinstance(name, str) or not isinstance(book, str):
                    raise ValueError()
                if action in ("register", "login"):
                    if action == "register":
                        desk.register(name, data.get("password"))
                    user = desk.login(name, data.get("password"))
                    with guard:
                        sessions.pop(token, None)
                        token = secrets.token_urlsafe(32)
                        sessions[token] = (user, time.monotonic() + 1800)
                    self.new_cookie = (
                        f"sid={token}; Path=/; HttpOnly; SameSite=Strict; Max-Age=1800"
                    )
                    message = "Signed in as " + user + "."
                elif action == "logout":
                    with guard:
                        sessions.pop(token, None)
                    self.new_cookie = (
                        "sid=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0"
                    )
                    user = None
                    message = "Signed out."
                elif action == "account":
                    pass
                elif not user:
                    raise Denied("Sign in before using the circulation desk.")
                elif action == "borrow":
                    message = desk.borrow(user, book, data.get("qty"))
                elif action == "return":
                    message = desk.give_back(user, data.get("loan"), data.get("qty"))
                elif action == "hold":
                    message = desk.hold(user, book)
                elif action == "cancel":
                    message = desk.cancel(user, book)
                elif action == "settle":
                    message = desk.settle(user, name)
                else:
                    raise CatalogError("Unknown action. Reload the page.")
                self.send_json(
                    {
                        "message": message,
                        "account": desk.account(user) if user else None,
                    }
                )
            except Denied as exc:
                self.send_json({"message": str(exc)}, 403)
            except CatalogError as exc:
                self.send_json({"message": str(exc)}, 400)
            except (ValueError, TypeError, CookieError):
                self.send_json(
                    {"message": "Invalid input. Check the fields and retry."}, 400
                )
            except Exception:
                self.send_json(
                    {
                        "message": "Service unavailable. Refresh your account before retrying."
                    },
                    503,
                )

        def do_GET(self):
            parts = urlsplit(self.path)
            if parts.path == "/api/search":
                query = parse_qs(parts.query, keep_blank_values=True).get("q", [""])[0]
                try:
                    records, total = catalog.search(query)
                    self.send_json(
                        {
                            "query": query,
                            "total": total,
                            "results": [r.public() for r in records],
                        }
                    )
                except EmptyQuery as exc:
                    self.send_json({"error": "empty_query", "message": str(exc)}, 400)
                except CatalogError as exc:
                    self.send_json({"error": "invalid_query", "message": str(exc)}, 400)
                except Exception:
                    self.send_json(
                        {
                            "error": "service_failure",
                            "message": "Search could not finish. Please retry.",
                        },
                        503,
                    )
                return
            if parts.path.startswith("/api/records/"):
                record_id = unquote(parts.path.removeprefix("/api/records/"))
                try:
                    self.send_json(catalog.get(record_id).public())
                except InvalidSelection as exc:
                    self.send_json(
                        {"error": "invalid_selection", "message": str(exc)}, 404
                    )
                except Exception:
                    self.send_json(
                        {
                            "error": "service_failure",
                            "message": "Record could not load. Please retry.",
                        },
                        503,
                    )
                return
            files = {
                "/": ("index.html", "text/html; charset=utf-8"),
                "/app.js": ("app.js", "text/javascript; charset=utf-8"),
                "/i18n.js": ("i18n.js", "text/javascript; charset=utf-8"),
                "/style.css": ("style.css", "text/css; charset=utf-8"),
            }
            if parts.path in files:
                name, kind = files[parts.path]
                self.send_bytes((WEB / name).read_bytes(), kind)
            else:
                self.send_json(
                    {"error": "not_found", "message": "Page not found."}, 404
                )

    return Handler


def serve(catalog: Catalog, host="127.0.0.1", port=8000):
    httpd = ThreadingHTTPServer((host, port), handler_for(catalog))
    print(f"AccessCatalog: http://{host}:{httpd.server_port}/")
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()
