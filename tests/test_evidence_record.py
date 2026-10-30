import json
import sqlite3
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlencode

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from electric_record.record import Record
from electric_record.views import worksheet
from electric_record.web import EvidenceServer


class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "records.sqlite3"
        self.time = "2026-01-01T12:00:00.000000+00:00"
        self.r = Record(self.path, lambda: self.time)
        self.house = self.r.add_subject("installation", "House")
        self.board = self.r.add_subject("board", "CU", self.house)
        self.circuit = self.r.add_subject("circuit", "Sockets", self.board)
        self.point = self.r.add_subject("point", "Socket 1", self.circuit)

    def tearDown(self):
        self.r.close()
        self.tmp.cleanup()

    def evidence(self, **kwargs):
        data = {
            "subject_id": self.point,
            "field": "zs",
            "kind": "measurement",
            "state": "recorded",
            "value": "0.40",
            "observed_on": "2025-12-01",
            "source": "operator / test log",
            "method": "loop test, conditions recorded",
            "qualification": "",
        }
        data.update(kwargs)
        return self.r.add_evidence(data)

    def cell(self, snapshot, field="zs"):
        return next(
            c
            for c in snapshot["cells"]
            if c["subject"]["id"] == self.point and c["field"]["key"] == field
        )

    def test_independent_observed_and_recorded_dates(self):
        ident = self.evidence()
        before = self.r.snapshot(recorded_through="2025-12-31")
        self.assertNotIn(ident, before["included_evidence_ids"])
        retrospect = self.r.snapshot(observed_through="2025-12-02")
        self.assertIn(ident, retrospect["included_evidence_ids"])
        too_early = self.r.snapshot(observed_through="2025-11-30")
        self.assertNotIn(ident, too_early["included_evidence_ids"])

    def test_unknown_date_retained_and_flagged(self):
        self.evidence(kind="transcription", observed_on=None)
        cell = self.cell(self.r.snapshot(observed_through="2020-01-01"))
        self.assertTrue(cell["evidence"])
        self.assertTrue(any("date unknown" in x for x in cell["issues"]))

    def test_no_latest_wins(self):
        self.evidence(value="0.40")
        self.evidence(value="0.60", observed_on="2026-01-02")
        cell = self.cell(self.r.snapshot())
        self.assertEqual(cell["status"], "multiple_values")
        self.assertIsNone(cell["candidate_value"])
        self.assertEqual(len(cell["evidence"]), 2)

    def test_correction_preserves_history_and_cutoff(self):
        old = self.evidence()
        self.time = "2026-02-01T12:00:00.000000+00:00"
        new = self.evidence(
            value="0.41", supersedes_id=old, qualification="Corrected transcription"
        )
        current = self.cell(self.r.snapshot())
        self.assertEqual([r["id"] for r in current["evidence"]], [new])
        self.assertEqual([r["id"] for r in current["superseded_evidence"]], [old])
        earlier = self.cell(self.r.snapshot(recorded_through="2026-01-31"))
        self.assertEqual([r["id"] for r in earlier["evidence"]], [old])

    def test_correction_must_match_subject_and_field(self):
        old = self.evidence()
        with self.assertRaises(ValueError):
            self.evidence(field="r1r2", supersedes_id=old, qualification="wrong field")

    def test_zero_and_missing_are_distinct(self):
        self.evidence(value=0)
        self.assertEqual(self.cell(self.r.snapshot())["candidate_value"], "0")
        with self.assertRaises(ValueError):
            self.evidence(state="not_tested", value="0", qualification="not tested")
        self.evidence(
            state="inaccessible", value=None, qualification="Furniture prevents access"
        )
        self.assertEqual(self.cell(self.r.snapshot())["status"], "mixed_states")

    def test_validation_of_numeric_date_and_method(self):
        for value in ("NaN", "Infinity", "-1", "abc"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                self.evidence(value=value)
        for kwargs in (
            {"observed_on": None},
            {"observed_on": "yesterday"},
            {"method": ""},
            {"source": ""},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.evidence(**kwargs)

    def test_instrument_reference_and_field_scope(self):
        with self.assertRaises(ValueError):
            self.evidence(instrument_id=self.circuit)
        with self.assertRaises(ValueError):
            self.evidence(field="ze")

    def test_snapshot_frozen_after_changes(self):
        self.evidence()
        ident = self.r.save_snapshot()
        old = self.r.saved(ident)
        self.evidence(value="0.60")
        self.assertEqual(old, self.r.saved(ident))
        self.assertNotEqual(
            old["included_evidence_ids"], self.r.snapshot()["included_evidence_ids"]
        )
        with self.assertRaises(sqlite3.IntegrityError):
            self.r.db.execute("UPDATE snapshots SET payload='{}'")
        with self.assertRaises(sqlite3.IntegrityError):
            self.r.db.execute("UPDATE evidence SET value='0'")

    def test_scope_includes_descendants_not_other_circuits(self):
        other = self.r.add_subject("circuit", "Other", self.board)
        scoped = self.r.snapshot(scope_id=self.circuit)
        self.assertEqual(
            {s["id"] for s in scoped["subjects"]}, {self.circuit, self.point}
        )
        self.assertNotIn(other, {s["id"] for s in scoped["subjects"]})

    def test_change_warning_not_automatic_invalidation(self):
        self.evidence()
        self.evidence(
            field="configuration_change", kind="observation", value="Socket replaced"
        )
        cell = self.cell(self.r.snapshot())
        self.assertEqual(cell["candidate_value"], "0.40")
        self.assertTrue(any("Configuration change" in x for x in cell["issues"]))

    def test_task_resolution_needs_matching_evidence(self):
        task = self.r.add_task(self.point, "zs", "Find appropriate loop result")
        wrong = self.evidence(field="r1r2")
        with self.assertRaises(ValueError):
            self.r.resolve_task(task, wrong)
        correct = self.evidence()
        self.r.resolve_task(task, correct)
        self.assertEqual(self.r.tasks()[0]["resolution_evidence_id"], correct)

    def test_backup_and_no_overwrite(self):
        self.evidence()
        target = Path(self.tmp.name) / "backup.sqlite3"
        self.r.backup(target)
        other = Record(target)
        try:
            self.assertEqual(
                other.db.execute("SELECT COUNT(*) FROM evidence").fetchone()[0], 1
            )
        finally:
            other.close()
        with self.assertRaises(ValueError):
            self.r.backup(target)

    def test_frozen_worksheet_expands_gaps_and_corrections(self):
        old = self.evidence()
        self.evidence(
            value="0.41", supersedes_id=old, qualification="Transcription correction"
        )
        html = worksheet(self.r.snapshot(scope_id=self.point), show_empty=True)
        self.assertNotIn("<details>", html)
        self.assertNotIn("<details >", html)
        self.assertIn("No evidence. Possible follow-up:", html)
        self.assertIn("Preserved corrected evidence", html)

    def test_html_escapes_untrusted_evidence(self):
        self.evidence(
            field="inspection", kind="observation", value="<script>alert(1)</script>"
        )
        html = worksheet(self.r.snapshot())
        self.assertNotIn("<script>", html)
        self.assertIn("&lt;script&gt;", html)


class ImportTests(unittest.TestCase):
    def test_idempotent_historical_import_without_promotion(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "legacy.json"
            data = {
                "installation": {"address": "Example", "ze_reported_ohm": 0.2},
                "provisional_groups": [
                    {"id": "H", "description": "Historical group", "sheet": "Up"}
                ],
                "historical_results": [
                    {
                        "sheet": "Up",
                        "source_row": 4,
                        "location": "Socket",
                        "source": "old.xlsx",
                        "historical_date": "2022-04-15",
                        "raw_ohm": 0.81,
                        "baseline_ohm": 0.68,
                        "calculated_raw_minus_baseline_ohm": 0.13,
                        "note": "Spur?",
                    }
                ],
            }
            path.write_text(json.dumps(data))
            r = Record(Path(tmp) / "db")
            try:
                self.assertTrue(r.import_legacy(path))
                count = r.db.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
                self.assertFalse(r.import_legacy(path))
                self.assertEqual(
                    count, r.db.execute("SELECT COUNT(*) FROM evidence").fetchone()[0]
                )
                self.assertEqual(
                    r.db.execute(
                        "SELECT COUNT(*) FROM evidence WHERE kind='measurement'"
                    ).fetchone()[0],
                    0,
                )
                self.assertEqual(
                    r.db.execute(
                        "SELECT COUNT(*) FROM evidence WHERE field='zs'"
                    ).fetchone()[0],
                    0,
                )
                row = r.db.execute(
                    "SELECT * FROM evidence WHERE field='corrected_resistance'"
                ).fetchone()
                self.assertEqual(row["observed_on"], "2022-04-15")
                self.assertEqual(row["kind"], "calculation")
            finally:
                r.close()


class WebTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.path = Path(self.tmp.name) / "db"
        r = Record(self.path)
        self.subject = r.add_subject("installation", "House")
        r.close()
        self.server = EvidenceServer(("127.0.0.1", 0), self.path)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.tmp.cleanup()

    def post(self, path, data, headers=None):
        return urllib.request.urlopen(
            urllib.request.Request(
                self.base + path, urlencode(data).encode(), headers=headers or {}
            )
        )

    def test_routes_and_submission(self):
        for route in ["/", "/subjects", "/add", "/tasks", "/snapshots", "/export"]:
            with urllib.request.urlopen(self.base + route) as response:
                self.assertEqual(response.status, 200)
                if route != "/export":
                    self.assertIn(b"PARTIAL EVIDENCE", response.read())
        with self.post(
            "/evidence",
            {
                "token": self.server.token,
                "subject_id": self.subject,
                "field": "address",
                "kind": "reported",
                "state": "recorded",
                "value": "Example",
                "source": "owner",
                "method": "",
                "qualification": "not verified",
            },
        ) as response:
            self.assertIn(b"Example", response.read())
        with self.post(
            "/snapshots", {"token": self.server.token, "form": "eicr"}
        ) as response:
            self.assertIn(b"Frozen evidence", response.read())
        with urllib.request.urlopen(self.base + "/snapshot.json?id=1") as response:
            self.assertEqual(json.load(response)["form"], "eicr")

    def test_csrf_origin_host_and_body_protection(self):
        for data, headers, expected in [
            ({"token": "bad"}, {}, 403),
            ({"token": self.server.token}, {"Origin": "https://evil.example"}, 403),
            ({"token": self.server.token}, {"Host": "evil.example"}, 403),
        ]:
            with (
                self.subTest(headers=headers),
                self.assertRaises(urllib.error.HTTPError) as caught,
            ):
                self.post("/snapshots", data, headers)
            self.assertEqual(caught.exception.code, expected)

    def test_bad_filter_returns_actionable_error(self):
        with self.assertRaises(urllib.error.HTTPError) as caught:
            urllib.request.urlopen(self.base + "/worksheets?observed_through=yesterday")
        self.assertEqual(caught.exception.code, 400)


if __name__ == "__main__":
    unittest.main()
