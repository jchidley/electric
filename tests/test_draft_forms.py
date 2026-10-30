"""Draft-only safeguards and historical mapping tests; not electrical verification."""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import build_draft_forms
from build_draft_forms import validate


class DraftSafeguards(unittest.TestCase):
    def setUp(self):
        self.record = {
            "status": "incomplete_unsigned_evidence_draft",
            "eic": dict.fromkeys(["design_signatory", "construction_signatory", "inspection_signatory"]),
            "eicr": dict.fromkeys(["inspection_signatory", "authoriser", "overall_assessment"]),
            "historical_results": [{"current_test_result": None}],
        }

    def test_incomplete_unsigned_record_allowed(self):
        validate(self.record)

    def test_signatures_and_assessments_rejected(self):
        for section, keys in [("eic", self.record["eic"]), ("eicr", self.record["eicr"])]:
            for key in keys:
                record = copy.deepcopy(self.record)
                record[section][key] = "not allowed"
                with self.assertRaises(ValueError):
                    validate(record)

    def test_promotion_to_current_results_rejected(self):
        self.record["historical_results"][0]["current_test_result"] = 0
        with self.assertRaises(ValueError):
            validate(self.record)

    def test_final_status_rejected(self):
        self.record["status"] = "issued"
        with self.assertRaises(ValueError):
            validate(self.record)

class PrivateIdentityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.private = Path(self.temp.name)
        self.out = self.private / "forms"
        self.out.mkdir()
        for name, value in (("PRIVATE", self.private), ("OUT", self.out)):
            patcher = patch.object(build_draft_forms, name, value)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.identity = {
            "client_name": "Example Client",
            "client_address": "Example correspondence address",
            "installation_address": "Example installation address",
        }

    def write_identity(self, identity):
        (self.private / "form-identity.json").write_text(json.dumps(identity))

    def test_new_master_uses_private_identity(self):
        self.write_identity(self.identity)
        with patch.object(build_draft_forms, "historical_rows", return_value=[]):
            record = build_draft_forms.write_master()
        self.assertEqual(record["client"]["name"], self.identity["client_name"])
        self.assertEqual(record["client"]["address"], self.identity["client_address"])
        self.assertEqual(record["installation"]["address"], self.identity["installation_address"])
        self.assertEqual(json.loads((self.out / "house-record.json").read_text()), record)

    def test_missing_identity_fails_without_creating_master(self):
        with self.assertRaisesRegex(FileNotFoundError, "docs/form-drafts.md"):
            build_draft_forms.write_master()
        self.assertFalse((self.out / "house-record.json").exists())

    def test_invalid_identity_fails_without_creating_master(self):
        for identity in ([], {}, {**self.identity, "client_name": " "},
                         {**self.identity, "installation_address": 123}):
            with self.subTest(identity=identity):
                self.write_identity(identity)
                with self.assertRaisesRegex(ValueError, "non-empty text"):
                    build_draft_forms.write_master()
                self.assertFalse((self.out / "house-record.json").exists())

    def test_existing_master_preserved_without_identity_file(self):
        path = self.out / "house-record.json"
        original = '{"client": {"name": "Locally edited"}}\n'
        path.write_text(original)
        self.assertEqual(build_draft_forms.write_master(), json.loads(original))
        self.assertEqual(path.read_text(), original)


if __name__ == "__main__":
    unittest.main()
