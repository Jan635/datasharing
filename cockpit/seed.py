"""Beispieldaten für das Mandat Cockpit.

Alle Personen, Klienten und Zahlen sind erfunden. Datumswerte werden relativ zum
heutigen Tag erzeugt, damit Fälligkeiten und Zeitreihen immer aktuell wirken.
"""
from datetime import date, timedelta

import db

OKRS = [
    ("O1", "Führende Adresse für Board- und CEO-Mandate im DACH-Mittelstand", "Dr. Johanna Brandt", [
        dict(title="Neu gewonnene Board-Mandate (Aufsichtsrat/Beirat)", start_value=8, target_value=18, current_value=13, unit="", confidence=7),
        dict(title="Anteil Wiederbeauftragungen am Auftragseingang", start_value=42, target_value=55, current_value=48, unit="%", confidence=5),
        dict(title="Thought-Leadership-Studien veröffentlicht", start_value=0, target_value=3, current_value=2, unit="", confidence=9),
    ]),
    ("O2", "Profitabilität strukturell auf Zielniveau heben", "Markus Engel", [
        dict(title="EBIT-Marge (rollierend 12 Monate)", start_value=14.0, target_value=19.0, current_value=16.2, unit="%", confidence=5, link="baum"),
        dict(title="Personalkostenquote am Umsatz", start_value=63, target_value=58, current_value=61, unit="%", confidence=6),
        dict(title="Run-Rate-Einsparungen Programm „Fit for 2027“", start_value=0, target_value=1.8, current_value=0.72, unit="Mio €", confidence=6, link="programme"),
    ]),
    ("O3", "Delivery-Exzellenz wird zum Differenzierungsmerkmal", "Lena Hoffmann", [
        dict(title="Time-to-Shortlist (Median, Wochen)", start_value=8.5, target_value=6.0, current_value=7.1, unit="Wo", confidence=4, link="programme"),
        dict(title="Fill-Rate abgeschlossener Mandate", start_value=78, target_value=88, current_value=84, unit="%", confidence=6),
        dict(title="Klienten-NPS nach Placement", start_value=46, target_value=60, current_value=54, unit="", confidence=6),
    ]),
    ("O4", "Research-Plattform digitalisieren und skalieren", "Dr. Katrin Wolff", [
        dict(title="Mandate mit AI-gestütztem Longlisting", start_value=10, target_value=100, current_value=65, unit="%", confidence=7),
        dict(title="Kandidatenprofile jünger als 12 Monate", start_value=58, target_value=80, current_value=71, unit="%", confidence=8),
    ]),
]

KPIS = [
    ("Wachstum", "Umsatz pro Monat", "Mio €", "Plan 3,4 / Monat", "warn", [2.9, 3.0, 3.1, 3.3, 3.4, 3.2, 3.6, 3.5, 3.4, 3.8, 3.9, 3.7]),
    ("Wachstum", "Neue Mandate (rollierend 3 M.)", "", "Ziel ≥ 45", "warn", [44, 46, 45, 47, 43, 44, 42, 45, 43, 42, 40, 41]),
    ("Wachstum", "Pipeline gewichtet", "Mio €", "Ziel ≥ 20,0", "good", [17, 18, 18.5, 19, 19.4, 20.1, 19.8, 20.6, 21.2, 21.9, 22.3, 22.6]),
    ("Wachstum", "Win-Rate Pitches", "%", "Ziel ≥ 35 %", "good", [31, 33, 32, 34, 35, 36, 34, 37, 36, 38, 39, 38]),
    ("Delivery", "Fill-Rate", "%", "Ziel ≥ 88 %", "warn", [79, 80, 80, 81, 82, 81, 83, 82, 83, 84, 83, 84]),
    ("Delivery", "Time-to-Shortlist", "Wo", "Ziel ≤ 6,0", "bad", [8.4, 8.3, 8.1, 8.2, 7.9, 7.8, 7.6, 7.5, 7.4, 7.3, 7.2, 7.1]),
    ("Delivery", "Time-to-Placement", "Wo", "Ziel ≤ 15,0", "warn", [17.8, 17.5, 17.6, 17.2, 17.0, 16.9, 17.1, 16.8, 16.7, 16.6, 16.5, 16.4]),
    ("Delivery", "Placement-Retention 12 M.", "%", "Ziel ≥ 92 %", "warn", [92, 92, 91, 91, 90, 91, 90, 89, 90, 90, 90, 90]),
    ("Finanzen", "EBIT-Marge", "%", "Ziel 19,0 %", "warn", [14.0, 14.3, 14.6, 14.4, 15.0, 15.2, 15.4, 15.6, 15.8, 16.0, 16.1, 16.2]),
    ("Finanzen", "DSO (Forderungslaufzeit)", "Tage", "Ziel ≤ 45", "bad", [44, 45, 46, 47, 47, 48, 49, 50, 51, 51, 52, 52]),
    ("Finanzen", "Ø Honorar pro Mandat", "T€", "Ziel ≥ 115", "good", [108, 110, 111, 112, 113, 114, 115, 116, 116, 117, 118, 118]),
    ("Finanzen", "Umsatz pro Consultant", "T€", "Ziel ≥ 400", "good", [380, 385, 388, 392, 395, 398, 401, 404, 406, 409, 410, 412]),
    ("People", "Auslastung Consultants", "%", "Korridor 75–85 %", "good", [74, 76, 77, 79, 81, 80, 77, 75, 78, 80, 79, 78]),
    ("People", "Fluktuation (12 M.)", "%", "Ziel ≤ 10 %", "bad", [9.5, 9.8, 10.2, 10.6, 11.0, 11.4, 11.9, 12.3, 12.8, 13.0, 13.3, 13.5]),
    ("People", "eNPS", "", "Ziel ≥ 25", "warn", [28, 27, 27, 26, 25, 24, 24, 23, 23, 22, 22, 22]),
    ("Qualität", "Klienten-NPS", "", "Ziel ≥ 60", "warn", [46, 47, 48, 48, 49, 50, 51, 51, 52, 53, 54, 54]),
    ("Qualität", "Kandidaten-NPS", "", "Ziel ≥ 55", "good", [52, 53, 55, 55, 56, 57, 58, 58, 59, 60, 61, 61]),
    ("Qualität", "Off-Limits-Verstöße", "", "Ziel 0", "good", [0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0]),
]

PROJECTS = [
    # key, title, outcome, due (Tage ab heute), link, status
    ("valera", "Mandat CMO Valera Pharma", "Shortlist präsentiert und Finalisten bestätigt", 12, "O3", "good"),
    ("rheinwerk", "Mandat Vorstand Digital Rheinwerk", "Profil abgenommen, Longlist mit 60 Namen", 19, "O1", "warn"),
    ("nordhafen", "Mandat Aufsichtsrat Nordhafen Versicherung", "Mandatsvertrag unterschrieben", 14, "O1", "neutral"),
    ("kessler", "Mandat CFO Kessler Maschinenbau", "Placement bis Ende Q1 abgeschlossen", 60, "O3", "good"),
    ("ws2", "WS2 Standortkonsolidierung", "Fläche 2. OG zum 30.06. zurückgegeben", 29, "WS2", "warn"),
    ("ai", "AI-Longlisting Welle 3", "Alle Practices Healthcare & Tech nutzen das Tool", 34, "O4", "good"),
    ("gate", "PIP Stage-Gate-Prozess", "Neuer Suchprozess in allen Mandaten ab Januar", 34, "PIP", "good"),
    ("study", "Studie „Board Diversity DACH“", "Studie veröffentlicht, 3 Medienplatzierungen", 64, "O1", "bad"),
]

NEXT = [
    # Kontext, Titel, Projekt, Dauer, Energie, fällig (Tage ab heute oder None)
    ("@Telefon", "Referenzgespräch zu Kandidatin S. Albers führen", "kessler", "30 min", "mittel", 0),
    ("@Telefon", "Valera Pharma: Termin Shortlist-Präsentation fixieren", "valera", "10 min", "niedrig", 0),
    ("@Computer", "Shortlist-Report Valera Pharma (5 Kandidaten) finalisieren", "valera", "90 min", "hoch", 2),
    ("@Computer", "Longlist-Kriterien im AI-Tool für COO-Suche Solvik Energie anlegen", "ai", "45 min", "mittel", None),
    ("@Büro", "Stage-Gate-Template mit Research-Leads abstimmen", "gate", "60 min", "mittel", 4),
    ("@Klient", "Briefing Rheinwerk: Anforderungsprofil Vorstand Digital validieren", "rheinwerk", "2 h", "hoch", 3),
    ("@Unterwegs", "Interview-Notizen Kandidat Hamburg ins CRM übertragen", "rheinwerk", "20 min", "niedrig", None),
    ("@Agenda M. Engel", "Kündigungsfrist Mietvertrag 2. OG klären", "ws2", "5 min", "niedrig", None),
]

INBOX = [
    ("Rückruf Nordhafen Versicherung: Nachfolge Vorsitz Prüfungsausschuss", "Telefonnotiz"),
    ("Kandidat Dr. M. Vogt signalisiert Wechselbereitschaft (CFO-Profil, Industrie)", "LinkedIn"),
    ("Datenbank-Anbieter: Angebot Lizenzverlängerung liegt vor", "E-Mail"),
    ("Partnermeeting: Off-Limits-Liste Brightline Capital aktualisieren", "Meeting-Notiz"),
    ("Idee: Webinar „CEO-Nachfolge im Familienunternehmen“", "Eigene Notiz"),
]

WAITING = [
    ("Gehaltsband Vorstand Digital", "Rheinwerk, HR-Leitung", 22),
    ("Signierter Mandatsvertrag Solvik Energie", "Solvik, Rechtsabteilung", 18),
    ("Benchmark Honorarsätze für Preis-Hypothese", "Research-Team, T. Becker", 17),
    ("Angebot Nearshore-Hub: Mietvertrag", "Makler Lissabon", 25),
]

SOMEDAY = [
    "Practice Group Family Office aufbauen",
    "Alumni-Netzwerk platzierter Kandidaten formalisieren",
    "Büro in Wien eröffnen (Marktanalyse)",
    "Podcast-Reihe mit Aufsichtsratsvorsitzenden",
]

REFERENCE = [
    "Honorar-Benchmark Wettbewerber (PDF im DMS)",
    "Off-Limits-Policy, Stand aktuell",
]

BCG = [
    ("Service-Portfolio", "Bubble = Umsatz in Mio €", 6, [
        ("Executive & Expert Search", 21.5, 1.6, 4, "Melken und verteidigen: Honorarniveau halten, Cash in Assessment und Digital Research reinvestieren."),
        ("Management Assessment", 7.2, 1.3, 9, "Investieren: zwei zusätzliche Berater, Assessment als festen Baustein in Search-Mandate integrieren."),
        ("Leadership Development", 4.1, 0.45, 9.5, "Selektiv ausbauen: als Folgegeschäft nach Placements anbieten."),
        ("Succession Advisory", 2.6, 0.75, 13.5, "Pilotieren mit 3 Bestandskunden; Go/No-Go im nächsten Halbjahr."),
        ("Interim Management", 3.0, 0.3, 2, "Neu ausrichten oder mit Partnerfirma bündeln (WS5)."),
    ]),
    ("Klientenmärkte", "Bubble = Umsatz mit Branche in Mio €", 6, [
        ("Industrials & Automotive", 11.2, 1.8, 1, "Bestandskunden halten, Transformations-Mandate gezielt adressieren."),
        ("Healthcare & Life Sciences", 6.1, 1.15, 8.5, "Ausbauen: zweite Partnerin Healthcare, Fokus CMO/CSO-Rollen."),
        ("Private Equity Portfolio", 6.0, 1.5, 12.5, "Investieren: Rahmenverträge mit 4 Fonds, Off-Limits-Management professionalisieren."),
        ("Financial Services", 7.4, 0.8, 3, "Fill-Rate-Problem lösen (Diagnosebaum), sonst Kapazität umschichten."),
        ("Technology & Software", 5.3, 0.4, 13, "Wette prüfen: Principal Tech aufbauen, AI-Longlisting zuerst hier."),
        ("Energy & Infrastructure", 2.4, 0.35, 9, "Opportunistisch: über Solvik-Mandat Referenz schaffen."),
    ]),
]


def L(t, m, st, h, a, ws, o):
    return {"title": t, "metric": m, "status": st, "hypothesis": h, "analysis": a, "workstream": ws, "owner": o}


def N(t, m, children):
    return {"title": t, "metric": m, "children": children}


TREES = [
    ("Wie steigern wir die EBIT-Marge von 16,2 % auf 19,0 % bis Ende nächsten Jahres?", "Lösungsbaum (Hypothesen-getrieben)", "≈ 3,4 Mio € EBIT-Hebel benötigt",
     N("EBIT-Marge 16,2 % → 19,0 %", "Lücke 2,8 Pp.", [
         N("Umsatz profitabel steigern", "+1,6 Mio €", [
             N("Preis", "+0,7 Mio €", [
                 L("Honorarsatz C-Suite von 33 % auf 35 % anheben", "+0,5 Mio €", "ok", "Klienten akzeptieren 35 % bei garantierter Shortlist ≤ 6 Wochen.", "Benchmark von 6 Wettbewerbern; 11 Klienteninterviews.", "Pricing Task Force", "Dr. Johanna Brandt"),
                 L("Fixhonorar statt Erfolgshonorar bei Assessments", "+0,2 Mio €", "test", "Fixhonorar reduziert Abbruchrisiko und erhöht die Marge je Assessment.", "Auswertung von 42 Assessments läuft.", "Pricing Task Force", "Lena Hoffmann"),
             ]),
             N("Volumen", "+0,5 Mio €", [
                 L("Fill-Rate von 84 % auf 88 % heben", "+0,6 Mio €", "test", "Abgebrochene Mandate kosten Kapazität ohne Honorar.", "Siehe Diagnosebaum Fill-Rate FS.", "PIP Delivery Excellence", "Lena Hoffmann"),
                 L("Management Assessment als Cross-Sell in Search-Mandate", "+0,3 Mio €", "test", "30 % der Search-Klienten kaufen ein Assessment-Modul dazu.", "Pilot mit 8 Mandaten.", "Practice Management Assessment", "Sophie Lange"),
             ]),
             N("Mix", "+0,4 Mio €", [
                 L("Wachstum in Stars: Management Assessment & Healthcare", "+0,4 Mio €", "ok", "Höhere Honorare und Wiederbeauftragung in Star-Segmenten.", "BCG-Matrix, Segment-Deckungsbeiträge.", "OKR O1", "Dr. Johanna Brandt"),
             ]),
         ]),
         N("Kosten senken", "+1,8 Mio €", [
             N("Personalkosten", "+0,97 Mio €", [
                 L("Research-Nearshore-Hub", "+0,62 Mio €", "ok", "Longlisting und Mapping lassen sich ohne Qualitätsverlust bündeln.", "Pilot mit 14 Mandaten: Time-to-Longlist −22 %.", "WS1", "Dr. Katrin Wolff"),
                 L("Pyramide Partner : Associate von 1 : 2,5 auf 1 : 3,5", "+0,35 Mio €", "test", "Partner verbringen 35 % ihrer Zeit mit delegierbaren Tätigkeiten.", "Time-Tracking-Analyse läuft.", "HR / Partnerkreis", "Markus Engel"),
             ]),
             N("Sachkosten", "+0,96 Mio €", [
                 L("Standortkonsolidierung", "+0,45 Mio €", "ok", "Belegung 2. OG unter 40 % seit Hybrid-Modell.", "Belegungsdaten der letzten 3 Quartale.", "WS2", "Markus Engel"),
                 L("Datenbanken & Lizenzen bündeln", "+0,28 Mio €", "ok", "3 überlappende Kandidatendatenbanken, 1 reicht.", "Nutzungsanalyse: 71 % der Abfragen in einem Tool.", "WS3", "Lena Hoffmann"),
                 L("Reise- & Eventkosten", "+0,23 Mio €", "test", "Erstgespräche per Video ohne Effekt auf die Placement-Quote.", "Vergleich Placement-Quote nach Gesprächsformat.", "WS4", "Markus Engel"),
             ]),
             N("Portfolio", "+0,22 Mio €", [
                 L("Interim Management neu ausrichten oder abgeben", "+0,22 Mio €", "open", "Poor Dog: geringer Marktanteil, kaum Wachstum, bindet 2 FTE.", "Optionenpapier in Arbeit.", "WS5", "Dr. Johanna Brandt"),
             ]),
         ]),
     ])),
    ("Warum liegt die Fill-Rate in Financial Services bei 71 % (gesamt 84 %)?", "Diagnosebaum (Ursachen, MECE)", "9 abgebrochene FS-Mandate in 12 Monaten",
     N("Fill-Rate FS 71 % vs. 84 %", "9 Abbrüche", [
         N("Klientenseite", "4 von 9", [
             L("Anforderungsprofil ändert sich während der Suche", "4 Fälle", "ok", "Profile werden nach der Longlist neu definiert.", "Mandatsakten: 4 von 9 Abbrüchen mit Profiländerung nach Woche 5.", "PIP: Stage-Gate nach Longlist", "Tobias Reiter"),
             L("Klient besetzt intern", "2 Fälle", "test", "Interne Kandidaten werden zu spät offengelegt.", "Briefing-Checkliste wird ergänzt.", "PIP Delivery Excellence", "Tobias Reiter"),
         ]),
         N("Kandidatenmarkt", "3 von 9", [
             L("Off-Limits durch Bestandskunden", "−35 % Zielunternehmen", "ok", "Rahmenverträge mit 2 Banken sperren große Teile des Pools.", "Off-Limits-Mapping je Mandat.", "Off-Limits-Policy", "Lena Hoffmann"),
             L("Vergütung unter Marktniveau", "offen", "test", "Gehaltsbänder der Klienten 10–15 % unter Benchmark.", "Vergütungsbenchmark angefragt.", "Research", "Dr. Katrin Wolff"),
             L("Fit-&-Proper-Anforderungen verlängern Prozess", "keine Korrelation", "no", "Regulatorische Prüfung verursacht Abbrüche.", "Verworfen: Dauer ohne Zusammenhang mit Abbrüchen.", "–", "Tobias Reiter"),
         ]),
         N("Interner Prozess", "2 von 9", [
             L("Keine Kalibrierung nach der Longlist", "6 von 9 ohne Gate", "ok", "Fehlende Abstimmung führt zu einer falschen Shortlist.", "Prozessaudit.", "PIP: Stage-Gate", "Lena Hoffmann"),
             L("Partner-Kapazität FS ausgelastet (96 %)", "96 %", "ok", "Ein Partner führt 11 parallele Mandate.", "Auslastungsdaten aus der Zeiterfassung.", "Kapazitätsplanung", "Markus Engel"),
         ]),
     ])),
]

PROGRAMS = [
    dict(name="Fit for 2027", kind="savings", label="Kostensenkungsprogramm", sponsor="Markus Engel (CFO)",
         goal="1,8 Mio € Run-Rate-Einsparung bis Jahresende 2027", okr="O2", unit="T€",
         ws=[
             dict(code="WS1", name="Research-Nearshore-Hub", owner="Dr. Katrin Wolff", target=620, identified=680, realized=240, status="good", next_step="Mietvertrag unterschreiben (wartet auf Makler)"),
             dict(code="WS2", name="Standortkonsolidierung", owner="Markus Engel", target=450, identified=410, realized=120, status="warn", next_step="Kündigungsfrist 2. OG klären"),
             dict(code="WS3", name="Datenbanken & Lizenzen", owner="Lena Hoffmann", target=280, identified=310, realized=260, status="good", next_step="Angebot Verlängerung verhandeln"),
             dict(code="WS4", name="Reise- & Eventkosten", owner="Markus Engel", target=230, identified=190, realized=95, status="warn", next_step="Reiserichtlinie v2 an Partnerkreis"),
             dict(code="WS5", name="Interim Management neu ausrichten", owner="Dr. Johanna Brandt", target=220, identified=120, realized=0, status="bad", next_step="Optionenpapier fertigstellen"),
         ],
         miles=[("Jul", "Issue Tree & Baseline", "done"), ("Sep", "Workstreams gestartet", "done"), ("Nov", "Quick Wins realisiert", "now"),
                ("Mär", "Nearshore-Hub live", ""), ("Jun", "Fläche zurückgegeben", ""), ("Dez", "Run-Rate 1,8 Mio €", "")]),
    dict(name="Delivery Excellence", kind="pip", label="Performance Improvement Programm", sponsor="Lena Hoffmann (COO)",
         goal="Time-to-Shortlist ≤ 6 Wochen, Fill-Rate ≥ 88 %", okr="O3", unit="",
         ws=[
             dict(code="PIP-1", name="Stage-Gate-Suchprozess (Kalibrierung nach Longlist)", owner="Lena Hoffmann", metric="Mandate mit Gate", baseline="12 %", current="38 %", target_text="100 %", status="good"),
             dict(code="PIP-2", name="Fill-Rate Financial Services", owner="Tobias Reiter", metric="Fill-Rate FS", baseline="71 %", current="74 %", target_text="85 %", status="warn"),
             dict(code="PIP-3", name="AI-Longlisting Rollout", owner="Dr. Katrin Wolff", metric="Time-to-Longlist", baseline="3,1 Wo", current="2,2 Wo", target_text="1,5 Wo", status="good"),
             dict(code="PIP-4", name="Candidate Experience", owner="Sophie Lange", metric="Rückmeldung ≤ 48 h", baseline="55 %", current="63 %", target_text="90 %", status="warn"),
             dict(code="PIP-5", name="Partner-Coaching Mandatsführung", owner="Dr. Johanna Brandt", metric="Partner mit > 9 Mandaten", baseline="5", current="4", target_text="0", status="bad"),
         ],
         miles=[("Sep", "Diagnose abgeschlossen", "done"), ("Nov", "Stage-Gate-Pilot", "now"), ("Jan", "Rollout alle Practices", ""), ("Apr", "Review Fill-Rate FS", "")]),
]


def _months_back(today, n):
    """Liefert die letzten n Monate (JJJJ-MM), endend mit dem aktuellen Monat."""
    y, m = today.year, today.month
    out = []
    for _ in range(n):
        out.append(f"{y:04d}-{m:02d}")
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return list(reversed(out))


def seed(conn, today=None):
    """Ersetzt alle Fachdaten durch Beispieldaten. Firmenname und Claim bleiben erhalten."""
    today = today or date.today()
    db.wipe_data(conn)

    def C(res, **kw):
        return db.create(conn, res, kw)["id"]

    def d(days):
        return None if days is None else (today + timedelta(days=days)).isoformat()

    h2 = today.month > 6
    db.set_settings(conn, {
        "cycle_name": f"{'H2' if h2 else 'H1'} {today.year}",
        "cycle_start": date(today.year, 7 if h2 else 1, 1).isoformat(),
        "cycle_end": date(today.year, 12 if h2 else 6, 31 if h2 else 30).isoformat(),
    })
    if not db.get_settings(conn)["user_name"]:
        db.set_settings(conn, {"user_name": "Johanna"})

    for i, (code, title, owner, krs) in enumerate(OKRS):
        oid = C("objectives", code=code, title=title, owner=owner, sort=i)
        for j, kr in enumerate(krs):
            C("key_results", objective_id=oid, sort=j, **kr)

    periods = _months_back(today, 12)
    for i, (cat, name, unit, tgt, st, values) in enumerate(KPIS):
        kid = C("kpis", category=cat, name=name, unit=unit, target_text=tgt, status=st, sort=i)
        for period, value in zip(periods, values):
            C("kpi_values", kpi_id=kid, period=period, value=value)

    pid = {}
    for key, title, outcome, due, link, st in PROJECTS:
        pid[key] = C("gtd_projects", title=title, outcome=outcome, due=d(due), link=link, status=st)
    for ctx, title, proj, dur, en, due in NEXT:
        C("gtd_items", list="next", title=title, context=ctx, project_id=pid[proj], duration=dur, energy=en, due=d(due))
    for title, note in INBOX:
        C("gtd_items", list="inbox", title=title, note=note)
    for title, who, since in WAITING:
        C("gtd_items", list="waiting", title=title, who=who, since=d(-since))
    for title in SOMEDAY:
        C("gtd_items", list="someday", title=title)
    for title in REFERENCE:
        C("gtd_items", list="reference", title=title)
    db.add_default_review(conn)

    for i, (title, sub, mid, items) in enumerate(BCG):
        sid = C("bcg_sets", title=title, subtitle=sub, growth_mid=mid, sort=i)
        for name, rev, rs, g, strat in items:
            C("bcg_items", set_id=sid, name=name, revenue=rev, rel_share=rs, growth=g, strategy=strat)

    for i, (question, kind, gap, root) in enumerate(TREES):
        tid = C("trees", question=question, kind=kind, gap=gap, sort=i, root_title=root["title"])
        root_id = conn.execute("SELECT id FROM tree_nodes WHERE tree_id = ? AND parent_id IS NULL", (tid,)).fetchone()["id"]
        db.update(conn, "tree_nodes", root_id, {"metric": root["metric"]})

        def add(children, parent_id):
            for k, node in enumerate(children):
                kids = node.get("children")
                fields = {key: v for key, v in node.items() if key != "children"}
                nid = C("tree_nodes", tree_id=tid, parent_id=parent_id, sort=k, **fields)
                if kids:
                    add(kids, nid)

        add(root["children"], root_id)

    for i, p in enumerate(PROGRAMS):
        p = dict(p)
        ws, miles = p.pop("ws"), p.pop("miles")
        prid = C("programs", sort=i, **p)
        for k, w in enumerate(ws):
            C("workstreams", program_id=prid, sort=k, **w)
        for k, (label, title, state) in enumerate(miles):
            C("milestones", program_id=prid, date_label=label, title=title, state=state, sort=k)
