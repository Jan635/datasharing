# Mandat Cockpit

Projektmanagement für Executive Search mit OKRs, KPI Health, Getting Things Done,
BCG-Matrix, Issue Trees und Programmen (Kostensenkung, Performance Improvement).

Das Backend ist in Python geschrieben und speichert in SQLite. Es nutzt nur die
Standardbibliothek, es muss also nichts installiert werden. Die Oberfläche ist eine
einzelne HTML-Datei, die der Server mit ausliefert.

## Start

```bash
python3 cockpit/server.py
```

Dann `http://127.0.0.1:8000` im Browser öffnen. Die Datenbank liegt in
`cockpit/cockpit.db` und wird beim ersten Start leer angelegt.

Optionen:

| Option | Wirkung |
|---|---|
| `--port 8080` | anderer Port |
| `--db pfad/zur.db` | andere Datenbankdatei |
| `--sample-data` | leere Datenbank beim Start mit Beispieldaten füllen |
| `--reset` | alle Daten vor dem Start löschen |
| `--host 0.0.0.0` | im lokalen Netz erreichbar machen (ohne Login, nur in vertrauenswürdigen Netzen) |

## Schritt für Schritt befüllen

Die Seite **Einrichtung** führt durch sieben Schritte:

1. Unternehmen und OKR-Zyklus (daraus wird der Soll-Fortschritt berechnet)
2. Objectives und Key Results
3. KPIs und Monatswerte
4. GTD: Inbox erfassen und klären, Projekte, Weekly Review
5. BCG-Matrix mit Segmenten
6. Issue Tree mit Unterpunkten und Hypothesen
7. Programme mit Workstreams und Meilensteinen

Jeder Eintrag lässt sich über das Stift-Symbol bearbeiten und über den Papierkorb
löschen. Auf derselben Seite erzeugt **Beispieldaten generieren** eine komplette
Beispielfirma. Alle Personen, Klienten und Zahlen darin sind erfunden.
**Export (JSON)** lädt alle Daten herunter.

## API

Alle Antworten sind JSON. Fehler kommen als `{"error": "…"}` mit Status 4xx.

| Methode | Pfad | Zweck |
|---|---|---|
| GET | `/api/state` | alle Daten und Einstellungen auf einmal |
| GET | `/api/export` | wie `state`, zum Herunterladen |
| GET / PUT | `/api/settings` | Firmenname, Claim, Name, OKR-Zyklus |
| GET / POST | `/api/<ressource>` | auflisten (Filter per Query, z. B. `?tree_id=1`) / anlegen |
| GET / PATCH / DELETE | `/api/<ressource>/<id>` | lesen / ändern / löschen |
| POST | `/api/gtd_items/<id>/clarify` | Inbox-Eintrag klären: `{"to": "next" \| "project" \| "done" \| "waiting" \| "someday" \| "reference" \| "trash", …}` |
| POST | `/api/review_items/reset` | Weekly-Review-Haken zurücksetzen |
| POST | `/api/review_items/defaults` | Standard-Checkliste einfügen |
| POST | `/api/sample-data` | Beispieldaten laden (`{"replace": true}` ersetzt vorhandene Daten) |
| POST | `/api/reset` | alles löschen |

Ressourcen: `objectives`, `key_results`, `kpis`, `kpi_values`, `gtd_projects`,
`gtd_items`, `review_items`, `bcg_sets`, `bcg_items`, `trees`, `tree_nodes`,
`programs`, `workstreams`, `milestones`. Welche Felder es gibt, steht in
`RESOURCES` in `db.py`. Unbekannte Felder werden abgelehnt.

Das Backend hält die Daten konsistent: Wird ein Objective gelöscht, verschwinden
seine Key Results. Jeder Issue Tree hat genau einen Ursprungsknoten, und Knoten
können nicht unter ihren eigenen Unterpunkten hängen. Pro KPI gibt es höchstens
einen Wert je Monat.

## Tests

```bash
python3 -m unittest cockpit/test_api.py -v
```

## Dateien

| Datei | Inhalt |
|---|---|
| `server.py` | HTTP-Server, Routing, Kommandozeile |
| `db.py` | Schema, Validierung, CRUD, GTD-Klärung |
| `seed.py` | Beispieldaten |
| `static/index.html` | Oberfläche |
| `test_api.py` | API-Tests |
