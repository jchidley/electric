"""Template fidelity and correct evidence-to-cell placement.

Real private IET PDFs are required for layout tests; never substitute homemade
templates to make these tests pass. Tests skip if licensed/private inputs absent.
"""

import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

import pymupdf as pdf

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from electric_record.iet_pdf import (
    MAIN_FIELDS,
    MINOR_FIELDS,
    TEMPLATE_INFO,
    TEMPLATES,
    canonical_page,
    open_template,
    render,
    save,
)
from electric_record.record import Record


@unittest.skipUnless(
    all((TEMPLATES / info[0]).exists() for info in TEMPLATE_INFO.values()),
    "Private original IET A4 PDF templates required",
)
class IETPDFTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.r = Record(Path(self.tmp.name) / "db")
        self.house = self.r.add_subject("installation", "Example house")
        self.board = self.r.add_subject("board", "Test board", self.house)
        self.circuit = self.r.add_subject("circuit", "Test circuit", self.board)
        self.point = self.r.add_subject("point", "Test socket", self.circuit)

    def tearDown(self):
        self.r.close()
        self.tmp.cleanup()

    def evidence(self, sid, key, value, kind="reported", **more):
        return self.r.add_evidence(
            dict(
                subject_id=sid,
                field=key,
                kind=kind,
                state="recorded",
                value=value,
                observed_on="2026-10-01",
                source="synthetic test only",
                method="Synthetic fixture, not a real test",
                qualification="Unverified test fixture",
                **more,
            )
        )

    def test_all_original_pages_are_retained_pixel_exact_without_overlays(self):
        for kind in TEMPLATE_INFO:
            with self.subTest(kind=kind):
                # No circuit names or filled cells on these main/checklist/guidance pages.
                snapshot = self.r.snapshot(form=kind, scope_id=self.house)
                data, manifest = render(snapshot)
                out = pdf.open(stream=data, filetype="pdf")
                src, _ = open_template(kind)
                covered = {p["template_page"] for p in manifest["template_pages"]}
                self.assertEqual(covered, set(range(1, len(src) + 1)))
                for origin in manifest["template_pages"]:
                    source_index = origin["template_page"] - 1
                    if source_index in (3, 4) and kind != "minor":
                        continue  # separate column/layout assertions below
                    if kind == "minor" and source_index == 1:
                        continue  # test subject description is intentionally overlaid
                    canonical = canonical_page(src, source_index)
                    actual = out[origin["output_page"] - 1]
                    expected = canonical[0]
                    clip = pdf.Rect(0, 12, expected.rect.width, expected.rect.height)
                    self.assertEqual(
                        actual.get_pixmap(clip=clip).samples,
                        expected.get_pixmap(clip=clip).samples,
                    )
                    canonical.close()
                out.close()
                src.close()

    def test_numbered_columns_map_to_correct_physical_cells(self):
        fields = {
            "circuit_number": "C01",
            "wiring_code": "A",
            "reference_method": "C",
            "point_count": "8",
            "live_csa": "2.5",
            "cpc_csa": "1.5",
            "ocpd_standard": "60898",
            "ocpd_type": "B",
            "ocpd_rating": "32",
            "breaking_capacity": "6",
            "max_zs": "1.37",
            "rcd_standard": "61009",
            "rcd_type": "A",
            "rcd_idn": "30",
            "rcd_rating": "40",
            "r1": "0.31",
            "rn": "0.32",
            "r2": "0.51",
            "r1r2": "0.21",
            "cpc_r2": "0.12",
            "ir_voltage": "500",
            "ir_ll": "200",
            "ir_le": "201",
            "polarity": "OK",
            "zs": "0.42",
            "rcd_time": "22",
            "rcd_button": "OK",
            "afdd_button": "N/A",
        }
        for key, value in fields.items():
            self.evidence(self.circuit, key, value)
        self.evidence(self.board, "board_reference", "DB-1")
        self.evidence(self.house, "ze", "0.20")
        for kind in ("eic", "eicr"):
            data, manifest = render(self.r.snapshot(form=kind))
            out = pdf.open(stream=data, filetype="pdf")
            for key, value in fields.items():
                placements = [
                    p
                    for p in manifest["placements"]
                    if p["subject_id"] == self.circuit and p["field"] == key
                ]
                self.assertTrue(placements, key)
                for placement in placements:
                    rect = pdf.Rect(placement["rect"])
                    page = out[placement["page"] - 1]
                    self.assertIn(value + "*", page.get_textbox(rect), key)
                    for word in page.get_text("words", clip=rect):
                        self.assertTrue(
                            (rect + (-0.1, -0.1, 0.1, 0.1)).contains(
                                pdf.Rect(word[:4])
                            ),
                            key,
                        )
            out.close()

    def test_no_implied_ze_to_zdb_psc_to_ipf_or_point_to_circuit_promotion(self):
        self.evidence(self.house, "ze", "0.2")
        self.evidence(self.house, "psc", "2.1")
        self.evidence(self.point, "corrected_resistance", "0.13", kind="calculation")
        for kind in ("eic", "eicr", "minor"):
            _, manifest = render(self.r.snapshot(form=kind))
            fields = {p["field"] for p in manifest["placements"]}
            self.assertNotIn("ipf", fields)
            self.assertNotIn("zdb", fields)
            self.assertNotIn("r1r2", fields)

    def test_conflicting_values_reference_annex_and_preserve_both(self):
        self.evidence(self.house, "ze", "0.2")
        self.evidence(self.house, "ze", "0.3")
        data, manifest = render(self.r.snapshot())
        entry = next(p for p in manifest["placements"] if p["field"] == "ze")
        self.assertEqual(entry["text"], "See annex*")
        out = pdf.open(stream=data, filetype="pdf")
        text = "\n".join(p.get_text() for p in out)
        self.assertIn("0.2 ohm", text)
        self.assertIn("0.3 ohm", text)

    def test_board_separation_and_schedule_overflow_use_original_pages(self):
        for i in range(25):
            self.r.add_subject("circuit", f"Extra {i}", self.board)
        other = self.r.add_subject("board", "Other board", self.house)
        self.r.add_subject("circuit", "Other circuit", other)
        data, manifest = render(self.r.snapshot())
        # 26 circuits on board1 -> 3 pairs; 1 on board2 -> 1 pair.
        self.assertEqual(
            sum(p["template_page"] == 4 for p in manifest["template_pages"]), 4
        )
        self.assertEqual(
            sum(p["template_page"] == 5 for p in manifest["template_pages"]), 4
        )
        out = pdf.open(stream=data, filetype="pdf")
        details = [
            out[p["output_page"] - 1].get_text()
            for p in manifest["template_pages"]
            if p["template_page"] == 4
        ]
        self.assertIn("Other circuit", details[-1])
        self.assertNotIn("Other circuit", "".join(details[:-1]))

    def test_minor_works_uses_own_template_and_one_page_per_circuit(self):
        self.r.add_subject("circuit", "Second circuit", self.board)
        self.evidence(self.circuit, "r1r2", "0.25")
        data, manifest = render(self.r.snapshot(form="minor"))
        self.assertEqual(
            sum(p["template_page"] == 2 for p in manifest["template_pages"]), 2
        )
        out = pdf.open(stream=data, filetype="pdf")
        self.assertIn(
            "MINOR ELECTRICAL INSTALLATION WORKS CERTIFICATE", out[1].get_text()
        )
        entry = next(p for p in manifest["placements"] if p["field"] == "r1r2")
        self.assertIn(
            "0.25*", out[entry["page"] - 1].get_textbox(pdf.Rect(entry["rect"]))
        )

    def test_long_text_is_not_silently_truncated_and_unicode_survives_snapshot(self):
        text = "Unusually long address " * 40 + " Ω"
        self.evidence(self.house, "address", text)
        snapshot = self.r.snapshot()
        data, manifest = render(snapshot)
        entry = next(p for p in manifest["placements"] if p["field"] == "address")
        self.assertEqual(entry["text"], "*")
        out = pdf.open(stream=data, filetype="pdf")
        saved = json.loads(out.embfile_get("snapshot.json"))
        self.assertEqual(saved, snapshot)
        self.assertIn(
            "Unusually long address", "\n".join(page.get_text() for page in out)
        )
        self.assertEqual(
            hashlib.sha256(out.embfile_get("snapshot.json")).hexdigest(),
            manifest["snapshot_sha256"],
        )

    def test_main_and_minor_overlays_do_not_cover_printed_labels(self):
        for kind in TEMPLATE_INFO:
            source, _ = open_template(kind)
            mappings = list(MAIN_FIELDS[kind].items())
            if kind == "minor":
                mappings += [(key, (1, rect)) for key, rect in MINOR_FIELDS.items()]
            for key, (index, bounds) in mappings:
                rect = pdf.Rect(bounds)
                for block in source[index].get_text("rawdict")["blocks"]:
                    for line in block.get("lines", []):
                        for span in line["spans"]:
                            for char in span["chars"]:
                                if char["c"].isalnum():
                                    self.assertFalse(
                                        rect.intersects(pdf.Rect(char["bbox"])),
                                        (kind, key, char["c"]),
                                    )
            source.close()

    def test_template_change_fails_closed(self):
        directory = Path(self.tmp.name) / "templates"
        directory.mkdir()
        name = TEMPLATE_INFO["eic"][0]
        (directory / name).write_bytes((TEMPLATES / name).read_bytes() + b"changed")
        with self.assertRaisesRegex(ValueError, "template changed"):
            render(self.r.snapshot(form="eic"), directory)

    def test_export_does_not_overwrite_existing_file(self):
        path = Path(self.tmp.name) / "worksheet.pdf"
        save(self.r.snapshot(), path)
        with self.assertRaises(ValueError):
            save(self.r.snapshot(), path)


if __name__ == "__main__":
    unittest.main()
