#!/usr/bin/env python3
"""Mandat Cockpit: HTTP-Server mit JSON-API und SQLite.

Nur Python-Standardbibliothek. Start:
    python cockpit/server.py                 # http://127.0.0.1:8000
    python cockpit/server.py --sample-data   # leere Datenbank mit Beispieldaten füllen
"""
import argparse
import json
import mimetypes
import sqlite3
import sys
import threading
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qsl, urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
import db  # noqa: E402
import seed  # noqa: E402

STATIC_DIR = Path(__file__).resolve().parent / "static"
MAX_BODY = 1_000_000


class Handler(BaseHTTPRequestHandler):
    server_version = "MandatCockpit/1.0"
    db_path = "cockpit.db"
    quiet = False

    # ------------------------------------------------------------ Antworten
    def send_json(self, status, payload):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def send_empty(self, status=HTTPStatus.NO_CONTENT):
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def read_json(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            raise db.ApiError(413, "Anfrage ist zu groß.")
        if length == 0:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            raise db.ApiError(400, "Der Anfrageinhalt ist kein gültiges JSON.")

    def log_message(self, fmt, *args):
        if not self.quiet:
            sys.stderr.write("%s  %s\n" % (self.log_date_time_string(), fmt % args))

    # ------------------------------------------------------------ Routing
    def do_GET(self):
        self.dispatch("GET")

    def do_POST(self):
        self.dispatch("POST")

    def do_PUT(self):
        self.dispatch("PUT")

    def do_PATCH(self):
        self.dispatch("PATCH")

    def do_DELETE(self):
        self.dispatch("DELETE")

    def dispatch(self, method):
        url = urlparse(self.path)
        parts = [p for p in url.path.split("/") if p]
        if not parts or parts[0] != "api":
            if method != "GET":
                return self.send_json(405, {"error": "Methode nicht erlaubt."})
            return self.serve_static(url.path)
        conn = db.connect(self.db_path)
        try:
            with conn:
                result = self.api(method, parts[1:], dict(parse_qsl(url.query)), conn)
            if result is None:
                self.send_empty()
            else:
                status, payload = result
                self.send_json(status, payload)
        except db.ApiError as e:
            self.send_json(e.status, {"error": e.message})
        except sqlite3.IntegrityError as e:
            self.send_json(400, {"error": f"Daten verletzen eine Regel der Datenbank: {e}"})
        except Exception as e:  # pragma: no cover - letzte Absicherung
            self.log_message("Fehler: %r", e)
            self.send_json(500, {"error": "Interner Fehler im Server."})
        finally:
            conn.close()

    def api(self, method, p, query, conn):
        n = len(p)
        if n == 1 and p[0] == "health" and method == "GET":
            return 200, {"ok": True}
        if n == 1 and p[0] == "state" and method == "GET":
            return 200, db.state(conn)
        if n == 1 and p[0] == "export" and method == "GET":
            return 200, db.state(conn)
        if n == 1 and p[0] == "settings":
            if method == "GET":
                return 200, db.get_settings(conn)
            if method in ("PUT", "PATCH"):
                return 200, db.set_settings(conn, self.read_json())
        if n == 1 and p[0] == "sample-data" and method == "POST":
            body = self.read_json()
            replace = bool(body.get("replace", False)) if isinstance(body, dict) else False
            if not replace and not db.is_empty(conn):
                raise db.ApiError(409, "Es sind bereits Daten vorhanden. Mit {\"replace\": true} werden sie durch Beispieldaten ersetzt.")
            seed.seed(conn)
            return 200, db.state(conn)
        if n == 1 and p[0] == "reset" and method == "POST":
            db.reset_all(conn)
            return 200, db.state(conn)
        if n == 2 and p[0] == "review_items" and p[1] == "reset" and method == "POST":
            conn.execute("UPDATE review_items SET checked = 0")
            return 200, db.list_rows(conn, "review_items")
        if n == 2 and p[0] == "review_items" and p[1] == "defaults" and method == "POST":
            db.add_default_review(conn)
            return 200, db.list_rows(conn, "review_items")
        if n == 3 and p[0] == "gtd_items" and p[2] == "clarify" and method == "POST":
            return 200, db.clarify(conn, self.parse_id(p[1]), self.read_json())

        # Generisches CRUD: /api/<ressource>[/<id>]
        if n in (1, 2) and p[0] in db.RESOURCES:
            res = p[0]
            if n == 1:
                if method == "GET":
                    return 200, db.list_rows(conn, res, query)
                if method == "POST":
                    return 201, db.create(conn, res, self.read_json())
            else:
                row_id = self.parse_id(p[1])
                if method == "GET":
                    return 200, db.get(conn, res, row_id)
                if method in ("PUT", "PATCH"):
                    return 200, db.update(conn, res, row_id, self.read_json())
                if method == "DELETE":
                    db.delete(conn, res, row_id)
                    return None
            raise db.ApiError(405, "Methode nicht erlaubt.")
        raise db.ApiError(404, "Unbekannter API-Pfad.")

    @staticmethod
    def parse_id(value):
        if not value.isdigit():
            raise db.ApiError(400, "Die ID muss eine positive ganze Zahl sein.")
        return int(value)

    # ------------------------------------------------------------ Statische Dateien
    def serve_static(self, path):
        rel = "index.html" if path in ("", "/") else path.lstrip("/")
        target = (STATIC_DIR / rel).resolve()
        if STATIC_DIR not in target.parents or not target.is_file():
            return self.send_json(404, {"error": "Datei nicht gefunden."})
        data = target.read_bytes()
        ctype = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        if ctype.startswith("text/") or ctype in ("application/javascript", "image/svg+xml"):
            ctype += "; charset=utf-8"
        self.send_response(200)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-cache")
        self.end_headers()
        self.wfile.write(data)


def make_server(db_path, host="127.0.0.1", port=8000, quiet=False):
    db.init_db(db_path)
    handler = type("BoundHandler", (Handler,), {"db_path": str(db_path), "quiet": quiet})
    return ThreadingHTTPServer((host, port), handler)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Mandat Cockpit: Backend mit SQLite")
    ap.add_argument("--db", default=str(Path(__file__).resolve().parent / "cockpit.db"), help="Pfad zur SQLite-Datei")
    ap.add_argument("--host", default="127.0.0.1", help="Adresse (Standard: nur lokal)")
    ap.add_argument("--port", type=int, default=8000)
    ap.add_argument("--sample-data", action="store_true", help="Beispieldaten laden, falls die Datenbank leer ist")
    ap.add_argument("--reset", action="store_true", help="Alle Daten vor dem Start löschen")
    ap.add_argument("--open", action="store_true", help="Browser nach dem Start automatisch öffnen")
    args = ap.parse_args(argv)

    db.init_db(args.db)
    conn = db.connect(args.db)
    with conn:
        if args.reset:
            db.reset_all(conn)
            print("Datenbank geleert.")
        if args.sample_data:
            if db.is_empty(conn):
                seed.seed(conn)
                print("Beispieldaten geladen.")
            else:
                print("Datenbank enthält schon Daten, Beispieldaten wurden nicht geladen.")
    conn.close()

    url = f"http://{'127.0.0.1' if args.host in ('0.0.0.0', '') else args.host}:{args.port}"
    try:
        httpd = make_server(args.db, args.host, args.port)
    except OSError:
        print(f"Port {args.port} ist belegt. Läuft das Cockpit schon? Öffne {url} im Browser "
              f"oder starte mit einem anderen Port, z. B. --port 8001.")
        if args.open:
            webbrowser.open(url)
        sys.exit(1)
    print(f"Mandat Cockpit läuft auf {url}  (Datenbank: {args.db})")
    print("Zum Beenden dieses Fenster schließen oder Strg+C drücken.")
    if args.open:
        threading.Timer(0.8, webbrowser.open, args=(url,)).start()
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nBeendet.")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
