"""SQLite-Datenschicht für das Mandat Cockpit.

Alle Tabellen werden über eine Whitelist (RESOURCES) angesprochen. Feldnamen aus
Anfragen landen nie ungeprüft im SQL, Werte werden immer als Parameter übergeben.
"""
import math
import re
import sqlite3
from datetime import date

STATUS = ["", "good", "warn", "bad"]

SCHEMA = """
CREATE TABLE IF NOT EXISTS settings (
  key   TEXT PRIMARY KEY,
  value TEXT NOT NULL DEFAULT ''
);

-- OKR
CREATE TABLE IF NOT EXISTS objectives (
  id    INTEGER PRIMARY KEY,
  code  TEXT NOT NULL DEFAULT '',
  title TEXT NOT NULL,
  owner TEXT NOT NULL DEFAULT '',
  sort  INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS key_results (
  id            INTEGER PRIMARY KEY,
  objective_id  INTEGER NOT NULL REFERENCES objectives(id) ON DELETE CASCADE,
  title         TEXT NOT NULL,
  start_value   REAL,
  target_value  REAL NOT NULL,
  current_value REAL,
  unit          TEXT NOT NULL DEFAULT '',
  confidence    INTEGER,
  link          TEXT NOT NULL DEFAULT '',
  sort          INTEGER NOT NULL DEFAULT 0
);

-- KPI
CREATE TABLE IF NOT EXISTS kpis (
  id          INTEGER PRIMARY KEY,
  category    TEXT NOT NULL,
  name        TEXT NOT NULL,
  unit        TEXT NOT NULL DEFAULT '',
  target_text TEXT NOT NULL DEFAULT '',
  status      TEXT NOT NULL DEFAULT '',
  sort        INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS kpi_values (
  id     INTEGER PRIMARY KEY,
  kpi_id INTEGER NOT NULL REFERENCES kpis(id) ON DELETE CASCADE,
  period TEXT NOT NULL,
  value  REAL NOT NULL,
  UNIQUE (kpi_id, period)
);

-- GTD
CREATE TABLE IF NOT EXISTS gtd_projects (
  id      INTEGER PRIMARY KEY,
  title   TEXT NOT NULL,
  outcome TEXT NOT NULL DEFAULT '',
  due     TEXT,
  link    TEXT NOT NULL DEFAULT '',
  status  TEXT NOT NULL DEFAULT ''
);
CREATE TABLE IF NOT EXISTS gtd_items (
  id         INTEGER PRIMARY KEY,
  list       TEXT NOT NULL,
  title      TEXT NOT NULL,
  note       TEXT NOT NULL DEFAULT '',
  context    TEXT NOT NULL DEFAULT '',
  project_id INTEGER REFERENCES gtd_projects(id) ON DELETE SET NULL,
  duration   TEXT NOT NULL DEFAULT '',
  energy     TEXT NOT NULL DEFAULT '',
  due        TEXT,
  who        TEXT NOT NULL DEFAULT '',
  since      TEXT,
  done       INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS review_items (
  id      INTEGER PRIMARY KEY,
  title   TEXT NOT NULL,
  checked INTEGER NOT NULL DEFAULT 0,
  sort    INTEGER NOT NULL DEFAULT 0
);

-- BCG
CREATE TABLE IF NOT EXISTS bcg_sets (
  id         INTEGER PRIMARY KEY,
  title      TEXT NOT NULL,
  subtitle   TEXT NOT NULL DEFAULT '',
  growth_mid REAL NOT NULL DEFAULT 6,
  sort       INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS bcg_items (
  id        INTEGER PRIMARY KEY,
  set_id    INTEGER NOT NULL REFERENCES bcg_sets(id) ON DELETE CASCADE,
  name      TEXT NOT NULL,
  revenue   REAL,
  rel_share REAL NOT NULL,
  growth    REAL NOT NULL,
  strategy  TEXT NOT NULL DEFAULT ''
);

-- Issue Trees
CREATE TABLE IF NOT EXISTS trees (
  id       INTEGER PRIMARY KEY,
  question TEXT NOT NULL,
  kind     TEXT NOT NULL DEFAULT '',
  gap      TEXT NOT NULL DEFAULT '',
  sort     INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS tree_nodes (
  id         INTEGER PRIMARY KEY,
  tree_id    INTEGER NOT NULL REFERENCES trees(id) ON DELETE CASCADE,
  parent_id  INTEGER REFERENCES tree_nodes(id) ON DELETE CASCADE,
  title      TEXT NOT NULL,
  metric     TEXT NOT NULL DEFAULT '',
  status     TEXT NOT NULL DEFAULT '',
  hypothesis TEXT NOT NULL DEFAULT '',
  analysis   TEXT NOT NULL DEFAULT '',
  workstream TEXT NOT NULL DEFAULT '',
  owner      TEXT NOT NULL DEFAULT '',
  sort       INTEGER NOT NULL DEFAULT 0
);

-- Programme
CREATE TABLE IF NOT EXISTS programs (
  id      INTEGER PRIMARY KEY,
  name    TEXT NOT NULL,
  kind    TEXT NOT NULL,
  label   TEXT NOT NULL DEFAULT '',
  sponsor TEXT NOT NULL DEFAULT '',
  goal    TEXT NOT NULL DEFAULT '',
  okr     TEXT NOT NULL DEFAULT '',
  unit    TEXT NOT NULL DEFAULT 'T€',
  sort    INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS workstreams (
  id          INTEGER PRIMARY KEY,
  program_id  INTEGER NOT NULL REFERENCES programs(id) ON DELETE CASCADE,
  code        TEXT NOT NULL DEFAULT '',
  name        TEXT NOT NULL,
  owner       TEXT NOT NULL DEFAULT '',
  target      REAL,
  identified  REAL,
  realized    REAL,
  status      TEXT NOT NULL DEFAULT '',
  next_step   TEXT NOT NULL DEFAULT '',
  metric      TEXT NOT NULL DEFAULT '',
  baseline    TEXT NOT NULL DEFAULT '',
  current     TEXT NOT NULL DEFAULT '',
  target_text TEXT NOT NULL DEFAULT '',
  sort        INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS milestones (
  id         INTEGER PRIMARY KEY,
  program_id INTEGER NOT NULL REFERENCES programs(id) ON DELETE CASCADE,
  date_label TEXT NOT NULL,
  title      TEXT NOT NULL,
  state      TEXT NOT NULL DEFAULT '',
  sort       INTEGER NOT NULL DEFAULT 0
);

CREATE INDEX IF NOT EXISTS ix_kr_obj    ON key_results(objective_id);
CREATE INDEX IF NOT EXISTS ix_kv_kpi    ON kpi_values(kpi_id);
CREATE INDEX IF NOT EXISTS ix_items_prj ON gtd_items(project_id);
CREATE INDEX IF NOT EXISTS ix_bcg_set   ON bcg_items(set_id);
CREATE INDEX IF NOT EXISTS ix_node_tree ON tree_nodes(tree_id);
CREATE INDEX IF NOT EXISTS ix_node_par  ON tree_nodes(parent_id);
CREATE INDEX IF NOT EXISTS ix_ws_prg    ON workstreams(program_id);
CREATE INDEX IF NOT EXISTS ix_ms_prg    ON milestones(program_id);
"""

DEFAULT_SETTINGS = {
    "company": "PAWLIK Executive",
    "tagline": "Looking beyond the obvious",
    "user_name": "",
    "cycle_name": "",
    "cycle_start": "",
    "cycle_end": "",
}

DEFAULT_REVIEW = [
    "Physische und digitale Inboxen auf null",
    "Notizen aus Kandidateninterviews erfasst",
    "Kalender der letzten 2 Wochen gesichtet",
    "Kalender der nächsten 4 Wochen gesichtet",
    "Warten-auf-Liste nachgefasst",
    "Jedes Projekt hat eine nächste Aktion",
    "Mandats-Pipeline mit KPI-Cockpit abgeglichen",
    "OKR-Confidence aktualisiert",
    "Irgendwann/Vielleicht durchgesehen",
]


def f(type_, req=False, choices=None, ref=None, lo=None, hi=None):
    return {"type": type_, "req": req, "choices": choices, "ref": ref, "lo": lo, "hi": hi}


RESOURCES = {
    "objectives": {
        "code": f("text"), "title": f("text", True), "owner": f("text"), "sort": f("int"),
    },
    "key_results": {
        "objective_id": f("int", True, ref="objectives"), "title": f("text", True),
        "start_value": f("real"), "target_value": f("real", True), "current_value": f("real"),
        "unit": f("text"), "confidence": f("int", lo=1, hi=10),
        "link": f("text", choices=["", "baum", "programme"]), "sort": f("int"),
    },
    "kpis": {
        "category": f("text", True), "name": f("text", True), "unit": f("text"),
        "target_text": f("text"), "status": f("text", choices=STATUS), "sort": f("int"),
    },
    "kpi_values": {
        "kpi_id": f("int", True, ref="kpis"), "period": f("month", True), "value": f("real", True),
    },
    "gtd_projects": {
        "title": f("text", True), "outcome": f("text"), "due": f("date"), "link": f("text"),
        "status": f("text", choices=STATUS + ["neutral"]),
    },
    "gtd_items": {
        "list": f("text", True, choices=["inbox", "next", "waiting", "someday", "reference"]),
        "title": f("text", True), "note": f("text"), "context": f("text"),
        "project_id": f("int", ref="gtd_projects"), "duration": f("text"),
        "energy": f("text", choices=["", "niedrig", "mittel", "hoch"]), "due": f("date"),
        "who": f("text"), "since": f("date"), "done": f("bool"),
    },
    "review_items": {"title": f("text", True), "checked": f("bool"), "sort": f("int")},
    "bcg_sets": {
        "title": f("text", True), "subtitle": f("text"), "growth_mid": f("real"), "sort": f("int"),
    },
    "bcg_items": {
        "set_id": f("int", True, ref="bcg_sets"), "name": f("text", True),
        "revenue": f("real", lo=0), "rel_share": f("real", True, lo=0.01, hi=100),
        "growth": f("real", True, lo=-100, hi=1000), "strategy": f("text"),
    },
    "trees": {"question": f("text", True), "kind": f("text"), "gap": f("text"), "sort": f("int")},
    "tree_nodes": {
        "tree_id": f("int", True, ref="trees"), "parent_id": f("int", ref="tree_nodes"),
        "title": f("text", True), "metric": f("text"),
        "status": f("text", choices=["", "ok", "test", "no", "open"]),
        "hypothesis": f("text"), "analysis": f("text"), "workstream": f("text"),
        "owner": f("text"), "sort": f("int"),
    },
    "programs": {
        "name": f("text", True), "kind": f("text", True, choices=["savings", "pip"]),
        "label": f("text"), "sponsor": f("text"), "goal": f("text"), "okr": f("text"),
        "unit": f("text"), "sort": f("int"),
    },
    "workstreams": {
        "program_id": f("int", True, ref="programs"), "code": f("text"), "name": f("text", True),
        "owner": f("text"), "target": f("real", lo=0), "identified": f("real", lo=0),
        "realized": f("real", lo=0), "status": f("text", choices=STATUS),
        "next_step": f("text"), "metric": f("text"), "baseline": f("text"),
        "current": f("text"), "target_text": f("text"), "sort": f("int"),
    },
    "milestones": {
        "program_id": f("int", True, ref="programs"), "date_label": f("text", True),
        "title": f("text", True), "state": f("text", choices=["", "done", "now"]), "sort": f("int"),
    },
}

# Reihenfolge beim Löschen: abhängige Tabellen zuerst.
DATA_TABLES = [
    "kpi_values", "key_results", "gtd_items", "bcg_items", "tree_nodes", "workstreams",
    "milestones", "review_items", "objectives", "kpis", "gtd_projects", "bcg_sets", "trees",
    "programs",
]

ORDER = {"kpi_values": "kpi_id, period"}


class ApiError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


# ---------------------------------------------------------------- Verbindung

def connect(path):
    conn = sqlite3.connect(path, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(path):
    conn = connect(path)
    with conn:
        conn.executescript(SCHEMA)
        for k, v in DEFAULT_SETTINGS.items():
            conn.execute("INSERT OR IGNORE INTO settings(key, value) VALUES (?, ?)", (k, v))
    conn.close()


# ---------------------------------------------------------------- Validierung

_MONTH = re.compile(r"^\d{4}-(0[1-9]|1[0-2])$")


def _coerce(name, spec, value):
    t = spec["type"]
    empty = value is None or (isinstance(value, str) and value.strip() == "")
    if empty:
        if spec["req"]:
            raise ApiError(400, f"Feld „{name}“ darf nicht leer sein.")
        return "" if t == "text" else (0 if t == "bool" else None)
    if t == "text":
        if not isinstance(value, (str, int, float)) or isinstance(value, bool):
            raise ApiError(400, f"Feld „{name}“ erwartet Text.")
        v = str(value).strip()
        if len(v) > 4000:
            raise ApiError(400, f"Feld „{name}“ ist zu lang (max. 4000 Zeichen).")
        if spec["choices"] is not None and v not in spec["choices"]:
            raise ApiError(400, f"Feld „{name}“ erlaubt nur: {', '.join(c or '(leer)' for c in spec['choices'])}.")
        return v
    if t in ("real", "int"):
        if isinstance(value, bool):
            raise ApiError(400, f"Feld „{name}“ erwartet eine Zahl.")
        try:
            v = float(str(value).replace(",", ".")) if isinstance(value, str) else float(value)
        except (TypeError, ValueError):
            raise ApiError(400, f"Feld „{name}“ erwartet eine Zahl.")
        if math.isnan(v) or math.isinf(v):
            raise ApiError(400, f"Feld „{name}“ erwartet eine endliche Zahl.")
        if t == "int":
            if v != int(v):
                raise ApiError(400, f"Feld „{name}“ erwartet eine ganze Zahl.")
            v = int(v)
        if spec["lo"] is not None and v < spec["lo"]:
            raise ApiError(400, f"Feld „{name}“ muss mindestens {spec['lo']} sein.")
        if spec["hi"] is not None and v > spec["hi"]:
            raise ApiError(400, f"Feld „{name}“ darf höchstens {spec['hi']} sein.")
        return v
    if t == "bool":
        if isinstance(value, bool):
            return int(value)
        if value in (0, 1, "0", "1", "true", "false"):
            return 1 if value in (1, "1", "true") else 0
        raise ApiError(400, f"Feld „{name}“ erwartet true oder false.")
    if t == "date":
        try:
            return date.fromisoformat(str(value)).isoformat()
        except ValueError:
            raise ApiError(400, f"Feld „{name}“ erwartet ein Datum im Format JJJJ-MM-TT.")
    if t == "month":
        v = str(value).strip()
        if not _MONTH.match(v):
            raise ApiError(400, f"Feld „{name}“ erwartet einen Monat im Format JJJJ-MM.")
        return v
    raise ApiError(500, f"Unbekannter Feldtyp {t}")


def clean(resource, data, partial=False):
    if resource not in RESOURCES:
        raise ApiError(404, f"Unbekannte Ressource „{resource}“.")
    if not isinstance(data, dict):
        raise ApiError(400, "Der Anfrageinhalt muss ein JSON-Objekt sein.")
    fields = RESOURCES[resource]
    out = {}
    for k, v in data.items():
        if k == "id":
            continue
        if k not in fields:
            raise ApiError(400, f"Unbekanntes Feld „{k}“ für {resource}.")
        out[k] = _coerce(k, fields[k], v)
    if not partial:
        for k, spec in fields.items():
            if spec["req"] and k not in out:
                raise ApiError(400, f"Feld „{k}“ fehlt.")
    return out


def _check_refs(conn, resource, values):
    for k, v in values.items():
        ref = RESOURCES[resource][k]["ref"]
        if ref and v is not None:
            if not conn.execute(f"SELECT 1 FROM {ref} WHERE id = ?", (v,)).fetchone():
                raise ApiError(400, f"Verknüpfung „{k}“ zeigt auf einen Eintrag, den es nicht gibt (id {v}).")


def _check_tree_node(conn, values, node_id=None):
    """Hält die Baumstruktur konsistent: ein Ursprungsknoten je Baum, Eltern im selben Baum, keine Zyklen."""
    current = dict(get(conn, "tree_nodes", node_id)) if node_id else {}
    tree_id = values.get("tree_id", current.get("tree_id"))
    if node_id and "tree_id" in values and values["tree_id"] != current["tree_id"]:
        raise ApiError(400, "Ein Knoten kann nicht in einen anderen Baum verschoben werden.")
    parent_id = values.get("parent_id", current.get("parent_id"))
    if parent_id is None:
        if node_id and current.get("parent_id") is not None:
            raise ApiError(400, "Nur der Ursprungsknoten hat keinen übergeordneten Knoten.")
        if not node_id:
            if conn.execute("SELECT 1 FROM tree_nodes WHERE tree_id = ? AND parent_id IS NULL", (tree_id,)).fetchone():
                raise ApiError(400, "Dieser Baum hat bereits einen Ursprungsknoten. Bitte einen übergeordneten Knoten angeben.")
        return
    parent = conn.execute("SELECT tree_id FROM tree_nodes WHERE id = ?", (parent_id,)).fetchone()
    if not parent or parent["tree_id"] != tree_id:
        raise ApiError(400, "Der übergeordnete Knoten gehört nicht zu diesem Baum.")
    if node_id:
        cursor = parent_id
        while cursor is not None:
            if cursor == node_id:
                raise ApiError(400, "Ein Knoten kann nicht unter sich selbst oder einem seiner Unterpunkte hängen.")
            row = conn.execute("SELECT parent_id FROM tree_nodes WHERE id = ?", (cursor,)).fetchone()
            cursor = row["parent_id"] if row else None


# ---------------------------------------------------------------- CRUD

def _order(resource):
    if resource in ORDER:
        return ORDER[resource]
    return "sort, id" if "sort" in RESOURCES[resource] else "id"


def list_rows(conn, resource, filters=None):
    if resource not in RESOURCES:
        raise ApiError(404, f"Unbekannte Ressource „{resource}“.")
    where, params = [], []
    for k, v in (clean(resource, filters, partial=True) if filters else {}).items():
        if v is None:
            where.append(f"{k} IS NULL")
        else:
            where.append(f"{k} = ?")
            params.append(v)
    sql = f"SELECT * FROM {resource}" + (" WHERE " + " AND ".join(where) if where else "") + f" ORDER BY {_order(resource)}"
    return [dict(r) for r in conn.execute(sql, params)]


def get(conn, resource, row_id):
    if resource not in RESOURCES:
        raise ApiError(404, f"Unbekannte Ressource „{resource}“.")
    row = conn.execute(f"SELECT * FROM {resource} WHERE id = ?", (row_id,)).fetchone()
    if not row:
        raise ApiError(404, f"Eintrag {row_id} in {resource} nicht gefunden.")
    return dict(row)


def create(conn, resource, data):
    data = dict(data or {})
    root_title = data.pop("root_title", None) if resource == "trees" else None
    values = clean(resource, data)
    _check_refs(conn, resource, values)
    if resource == "tree_nodes":
        _check_tree_node(conn, values)
    cols = list(values)
    sql = f"INSERT INTO {resource} ({', '.join(cols)}) VALUES ({', '.join('?' for _ in cols)})"
    new_id = conn.execute(sql, [values[c] for c in cols]).lastrowid
    if resource == "trees":
        title = str(root_title).strip() if root_title else ""
        conn.execute("INSERT INTO tree_nodes (tree_id, parent_id, title) VALUES (?, NULL, ?)",
                     (new_id, title or values["question"]))
    return get(conn, resource, new_id)


def update(conn, resource, row_id, data):
    get(conn, resource, row_id)
    values = clean(resource, data, partial=True)
    if not values:
        raise ApiError(400, "Keine Felder zum Ändern übergeben.")
    _check_refs(conn, resource, values)
    if resource == "tree_nodes":
        _check_tree_node(conn, values, row_id)
    sets = ", ".join(f"{k} = ?" for k in values)
    conn.execute(f"UPDATE {resource} SET {sets} WHERE id = ?", [*values.values(), row_id])
    return get(conn, resource, row_id)


def delete(conn, resource, row_id):
    row = get(conn, resource, row_id)
    if resource == "tree_nodes" and row["parent_id"] is None:
        raise ApiError(400, "Der Ursprungsknoten wird zusammen mit dem Baum gelöscht.")
    conn.execute(f"DELETE FROM {resource} WHERE id = ?", (row_id,))


# ---------------------------------------------------------------- Einstellungen & Gesamtzustand

def get_settings(conn):
    out = dict(DEFAULT_SETTINGS)
    out.update({r["key"]: r["value"] for r in conn.execute("SELECT key, value FROM settings")})
    return out


def set_settings(conn, data):
    if not isinstance(data, dict):
        raise ApiError(400, "Der Anfrageinhalt muss ein JSON-Objekt sein.")
    for k, v in data.items():
        if k not in DEFAULT_SETTINGS:
            raise ApiError(400, f"Unbekannte Einstellung „{k}“.")
        v = "" if v is None else str(v).strip()
        if len(v) > 300:
            raise ApiError(400, f"Einstellung „{k}“ ist zu lang.")
        if k in ("cycle_start", "cycle_end") and v:
            try:
                date.fromisoformat(v)
            except ValueError:
                raise ApiError(400, f"Einstellung „{k}“ erwartet ein Datum im Format JJJJ-MM-TT.")
        conn.execute("INSERT INTO settings(key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value", (k, v))
    s = get_settings(conn)
    if s["cycle_start"] and s["cycle_end"] and s["cycle_end"] <= s["cycle_start"]:
        raise ApiError(400, "Das Zyklusende muss nach dem Zyklusbeginn liegen.")
    return s


def state(conn):
    out = {"settings": get_settings(conn)}
    for res in RESOURCES:
        out[res] = list_rows(conn, res)
    return out


def counts(conn):
    return {t: conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in DATA_TABLES}


def is_empty(conn):
    return sum(counts(conn).values()) == 0


def wipe_data(conn):
    for t in DATA_TABLES:
        conn.execute(f"DELETE FROM {t}")


def reset_all(conn):
    wipe_data(conn)
    conn.execute("DELETE FROM settings")
    for k, v in DEFAULT_SETTINGS.items():
        conn.execute("INSERT INTO settings(key, value) VALUES (?, ?)", (k, v))


def add_default_review(conn):
    start = conn.execute("SELECT COALESCE(MAX(sort), -1) + 1 FROM review_items").fetchone()[0]
    existing = {r["title"] for r in conn.execute("SELECT title FROM review_items")}
    for i, title in enumerate(t for t in DEFAULT_REVIEW if t not in existing):
        conn.execute("INSERT INTO review_items (title, sort) VALUES (?, ?)", (title, start + i))


# ---------------------------------------------------------------- GTD: Inbox klären

def clarify(conn, item_id, payload):
    """Verarbeitet einen Inbox-Eintrag nach GTD: Was ist es, ist es umsetzbar, was ist der nächste Schritt?"""
    item = get(conn, "gtd_items", item_id)
    if item["list"] != "inbox":
        raise ApiError(400, "Nur Einträge aus der Inbox können geklärt werden.")
    payload = dict(payload or {})
    to = payload.pop("to", None)
    today = date.today().isoformat()
    if to == "next":
        allowed = {k: payload[k] for k in ("context", "project_id", "duration", "energy", "due") if k in payload}
        return {"item": update(conn, "gtd_items", item_id, {"list": "next", **allowed})}
    if to == "waiting":
        return {"item": update(conn, "gtd_items", item_id, {"list": "waiting", "who": payload.get("who", ""), "since": payload.get("since") or today})}
    if to in ("someday", "reference"):
        return {"item": update(conn, "gtd_items", item_id, {"list": to})}
    if to == "done":
        return {"item": update(conn, "gtd_items", item_id, {"list": "next", "done": True, "context": item["context"] or "2-Minuten-Regel"})}
    if to == "trash":
        delete(conn, "gtd_items", item_id)
        return {"deleted": item_id}
    if to == "project":
        project = create(conn, "gtd_projects", {
            "title": payload.get("title") or item["title"],
            "outcome": payload.get("outcome", ""),
            "due": payload.get("due"),
            "link": payload.get("link", ""),
            "status": "neutral",
        })
        next_action = str(payload.get("next_action") or "").strip()
        if next_action:
            update(conn, "gtd_items", item_id, {"list": "next", "title": next_action, "project_id": project["id"],
                                                "context": payload.get("context", "")})
        else:
            delete(conn, "gtd_items", item_id)
        return {"project": project}
    raise ApiError(400, "Ziel „to“ muss next, project, done, waiting, someday, reference oder trash sein.")
