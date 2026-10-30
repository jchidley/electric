import tempfile
import unittest
from pathlib import Path

from electric_record import review
from electric_record.record import Record


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = Record(Path(self.tmp.name) / "db")
        self.house = self.r.add_subject("installation", "House")
        self.circuit = self.r.add_subject("circuit", "Historical sockets", self.house)
        self.point = self.r.add_subject("point", "Socket", self.circuit)

    def tearDown(self):
        self.r.close()
        self.tmp.cleanup()

    def add(self, field="address", value="Old address", sid=None, **extra):
        return self.r.add_evidence(
            dict(
                subject_id=sid or self.house,
                field=field,
                value=value,
                state="recorded",
                kind="reported",
                source="original letter",
                observed_on=None,
                qualification="Historical source",
                **extra,
            )
        )

    def test_home_contains_only_existing_information_not_expanded_gaps(self):
        self.add()
        html = review.home(self.r)
        self.assertIn("Old address", html)
        self.assertNotIn("without evidence", html)
        self.assertNotIn("no_evidence", html)
        self.assertNotIn("not a fresh verified test", html)
        self.assertNotIn("Maximum demand", html)

    def test_edit_preserves_history_and_frozen_snapshot(self):
        ident = self.add()
        frozen = self.r.save_snapshot()
        before = self.r.saved(frozen)
        changes = review.save_edits(
            self.r, self.house, {f"value_{ident}": "New address"}
        )
        self.assertEqual(len(changes), 1)
        row = review.active(self.r, self.house)[0]
        self.assertEqual(row["value"], "New address")
        self.assertEqual(row["supersedes_id"], ident)
        self.assertEqual(row["source"], "original letter")
        self.assertIsNone(row["observed_on"])
        self.assertEqual(before, self.r.saved(frozen))
        self.assertIn("Old address", review.editor(self.r, self.house, "token"))

    def test_noop_does_not_create_new_evidence(self):
        ident = self.add()
        self.assertEqual(
            review.save_edits(self.r, self.house, {f"value_{ident}": "Old address"}), []
        )

    def test_invalid_batch_rolls_back_earlier_valid_edit(self):
        address = self.add()
        ze = self.add("ze", "0.2")
        with self.assertRaises(ValueError):
            review.save_edits(
                self.r,
                self.house,
                {f"value_{address}": "New", f"value_{ze}": "invalid"},
            )
        self.assertEqual([r["id"] for r in review.active(self.r)], [address, ze])

    def test_stale_or_other_subject_submission_rejected(self):
        ident = self.add()
        with self.assertRaises(ValueError):
            review.save_edits(self.r, self.circuit, {f"value_{ident}": "Wrong target"})
        review.save_edits(self.r, self.house, {f"value_{ident}": "New"})
        with self.assertRaisesRegex(ValueError, "Reload"):
            review.save_edits(self.r, self.house, {f"value_{ident}": "Stale"})

    def test_conflicting_records_are_not_silently_removed(self):
        first = self.add()
        second = self.add(value="Other address")
        review.save_edits(self.r, self.house, {f"value_{first}": "Edited"})
        self.assertEqual(len(review.active(self.r)), 2)
        self.assertIn(second, [r["id"] for r in review.active(self.r)])
        self.assertIn("Different recorded values", review.home(self.r))

    def test_test_correction_preserves_date_method_and_new_tests_remain_separate(self):
        ident = self.r.add_evidence(
            {
                "subject_id": self.point,
                "field": "zs",
                "value": "0.3",
                "kind": "measurement",
                "state": "recorded",
                "observed_on": "2022-01-01",
                "source": "Test log",
                "method": "Original method",
                "qualification": "Old test",
            }
        )
        review.save_edits(self.r, self.point, {f"value_{ident}": "0.4"})
        corrected = review.active(self.r, self.point)[0]
        self.assertEqual(corrected["observed_on"], "2022-01-01")
        self.assertEqual(corrected["method"], "Original method")
        self.add("zs", "0.5", self.point)
        self.assertEqual(len(review.active(self.r, self.point)), 2)

    def test_history_groups_only_recorded_point_results_and_escapes_values(self):
        self.add("historical_note", "<script>unsafe</script>", self.point)
        html = review.history(self.r, self.circuit)
        self.assertIn("Historical sockets", html)
        self.assertIn("Correct this entry", html)
        self.assertIn("Record new test", html)
        self.assertIn("&lt;script&gt;", html)
        self.assertNotIn("<script>", html)
        self.assertNotIn("Maximum demand", html)
