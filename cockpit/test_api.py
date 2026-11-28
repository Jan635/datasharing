"""API-Tests für das Mandat Cockpit. Start: python -m unittest cockpit/test_api.py -v"""
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import server  # noqa: E402


class ApiTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        cls.httpd = server.make_server(os.path.join(cls.tmp.name, "test.db"), port=0, quiet=True)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        threading.Thread(target=cls.httpd.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()
        cls.tmp.cleanup()

    def setUp(self):
        self.call("POST", "/api/reset")

    def call(self, method, path, body=None, expect=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers={"Content-Type": "application/json"} if data else {})
        try:
            with urllib.request.urlopen(req) as r:
                status, raw = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, raw = e.code, e.read()
        if expect is not None:
            self.assertEqual(status, expect, raw)
        return status, (json.loads(raw) if raw else None)

    def test_starts_empty_and_serves_frontend(self):
        _, s = self.call("GET", "/api/state", expect=200)
        self.assertEqual(s["objectives"], [])
        self.assertEqual(s["settings"]["company"], "PAWLIK Executive")
        with urllib.request.urlopen(self.base + "/") as r:
            self.assertIn(b"Mandat Cockpit", r.read())
        self.call("GET", "/../db.py", expect=404)

    def test_okr_crud_and_cascade(self):
        _, o = self.call("POST", "/api/objectives", {"code": "O1", "title": "Marktführer Board-Mandate"}, expect=201)
        _, kr = self.call("POST", "/api/key_results", {"objective_id": o["id"], "title": "Board-Mandate", "start_value": 8,
                                                         "target_value": 18, "current_value": 13, "confidence": 7}, expect=201)
        _, kr = self.call("PATCH", f"/api/key_results/{kr['id']}", {"current_value": "14,5"}, expect=200)
        self.assertEqual(kr["current_value"], 14.5)
        self.call("POST", "/api/key_results", {"objective_id": o["id"], "title": "x", "target_value": 1, "confidence": 11}, expect=400)
        self.call("POST", "/api/key_results", {"objective_id": 999, "title": "x", "target_value": 1}, expect=400)
        self.call("POST", "/api/key_results", {"objective_id": o["id"], "title": "x", "target_value": 1, "evil; DROP": 1}, expect=400)
        self.call("DELETE", f"/api/objectives/{o['id']}", expect=204)
        _, s = self.call("GET", "/api/state")
        self.assertEqual(s["key_results"], [])

    def test_kpi_values_unique_per_month(self):
        _, k = self.call("POST", "/api/kpis", {"category": "Delivery", "name": "Fill-Rate", "unit": "%", "status": "warn"}, expect=201)
        self.call("POST", "/api/kpi_values", {"kpi_id": k["id"], "period": "2026-11", "value": 84}, expect=201)
        self.call("POST", "/api/kpi_values", {"kpi_id": k["id"], "period": "2026-11", "value": 85}, expect=400)
        self.call("POST", "/api/kpi_values", {"kpi_id": k["id"], "period": "2026-13", "value": 85}, expect=400)
        self.call("POST", "/api/kpis", {"category": "Delivery", "name": "X", "status": "purple"}, expect=400)

    def test_gtd_clarify_flow(self):
        ids = [self.call("POST", "/api/gtd_items", {"list": "inbox", "title": t}, expect=201)[1]["id"] for t in "abcde"]
        _, r = self.call("POST", f"/api/gtd_items/{ids[0]}/clarify", {"to": "next", "context": "@Telefon", "due": "2026-12-01"}, expect=200)
        self.assertEqual((r["item"]["list"], r["item"]["context"]), ("next", "@Telefon"))
        _, r = self.call("POST", f"/api/gtd_items/{ids[1]}/clarify", {"to": "project", "outcome": "Vertrag", "next_action": "Anrufen"}, expect=200)
        pid = r["project"]["id"]
        _, item = self.call("GET", f"/api/gtd_items/{ids[1]}", expect=200)
        self.assertEqual((item["title"], item["project_id"], item["list"]), ("Anrufen", pid, "next"))
        self.call("POST", f"/api/gtd_items/{ids[2]}/clarify", {"to": "waiting", "who": "HR"}, expect=200)
        self.call("POST", f"/api/gtd_items/{ids[3]}/clarify", {"to": "done"}, expect=200)
        self.call("POST", f"/api/gtd_items/{ids[4]}/clarify", {"to": "trash"}, expect=200)
        self.call("GET", f"/api/gtd_items/{ids[4]}", expect=404)
        self.call("POST", f"/api/gtd_items/{ids[0]}/clarify", {"to": "next"}, expect=400)  # nicht mehr in der Inbox
        self.call("DELETE", f"/api/gtd_projects/{pid}", expect=204)
        _, item = self.call("GET", f"/api/gtd_items/{ids[1]}", expect=200)
        self.assertIsNone(item["project_id"])

    def test_review_checklist(self):
        _, items = self.call("POST", "/api/review_items/defaults", expect=200)
        self.assertGreater(len(items), 5)
        self.call("PATCH", f"/api/review_items/{items[0]['id']}", {"checked": True}, expect=200)
        _, items = self.call("POST", "/api/review_items/reset", expect=200)
        self.assertFalse(any(i["checked"] for i in items))

    def test_tree_integrity(self):
        _, t = self.call("POST", "/api/trees", {"question": "Wie senken wir Kosten?", "root_title": "Kosten −1,8 Mio €"}, expect=201)
        _, nodes = self.call("GET", f"/api/tree_nodes?tree_id={t['id']}", expect=200)
        self.assertEqual(len(nodes), 1)
        root = nodes[0]
        self.assertEqual(root["title"], "Kosten −1,8 Mio €")
        _, a = self.call("POST", "/api/tree_nodes", {"tree_id": t["id"], "parent_id": root["id"], "title": "Personal"}, expect=201)
        _, b = self.call("POST", "/api/tree_nodes", {"tree_id": t["id"], "parent_id": a["id"], "title": "Pyramide", "status": "ok"}, expect=201)
        self.call("POST", "/api/tree_nodes", {"tree_id": t["id"], "title": "zweite Wurzel"}, expect=400)
        self.call("PATCH", f"/api/tree_nodes/{a['id']}", {"parent_id": b["id"]}, expect=400)  # Zyklus
        self.call("DELETE", f"/api/tree_nodes/{root['id']}", expect=400)
        _, t2 = self.call("POST", "/api/trees", {"question": "Andere Frage"}, expect=201)
        self.call("POST", "/api/tree_nodes", {"tree_id": t2["id"], "parent_id": a["id"], "title": "falscher Baum"}, expect=400)
        self.call("DELETE", f"/api/tree_nodes/{a['id']}", expect=204)
        self.call("GET", f"/api/tree_nodes/{b['id']}", expect=404)

    def test_settings_validation(self):
        self.call("PUT", "/api/settings", {"cycle_start": "2027-01-01", "cycle_end": "2027-06-30"}, expect=200)
        self.call("PUT", "/api/settings", {"cycle_end": "2026-01-01"}, expect=400)
        self.call("PUT", "/api/settings", {"unknown": "x"}, expect=400)

    def test_sample_data(self):
        _, s = self.call("POST", "/api/sample-data", {}, expect=200)
        self.assertEqual(len(s["objectives"]), 4)
        self.assertEqual(len(s["kpi_values"]), 18 * 12)
        self.assertEqual(len(s["bcg_sets"]), 2)
        self.assertEqual(len(s["trees"]), 2)
        self.call("POST", "/api/sample-data", {}, expect=409)
        _, s2 = self.call("POST", "/api/sample-data", {"replace": True}, expect=200)
        self.assertEqual(len(s2["objectives"]), 4)
        self.call("POST", "/api/reset", expect=200)
        _, s3 = self.call("GET", "/api/state")
        self.assertEqual(s3["kpis"], [])

    def test_bad_requests(self):
        self.call("GET", "/api/nope", expect=404)
        self.call("GET", "/api/objectives/abc", expect=400)
        self.call("PATCH", "/api/objectives/1", {"title": "x"}, expect=404)
        req = urllib.request.Request(self.base + "/api/objectives", data=b"{kaputt", method="POST", headers={"Content-Type": "application/json"})
        with self.assertRaises(urllib.error.HTTPError) as cm:
            urllib.request.urlopen(req)
        self.assertEqual(cm.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
