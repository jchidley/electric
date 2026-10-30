"""Regression checks for evidence extraction, not electrical validity."""
import csv
from pathlib import Path
import sys
import tempfile
import unittest
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from consolidate_evidence import extract_book

class ExtractionTests(unittest.TestCase):
    def test_values_and_shared_formulas_are_preserved_without_execution(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "test.xlsx"
            with ZipFile(source, "w") as z:
                z.writestr("xl/workbook.xml", '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets><sheet name="Test/Sheet" sheetId="1" r:id="rId1"/></sheets></workbook>')
                z.writestr("xl/_rels/workbook.xml.rels", '<Relationships><Relationship Id="rId1" Target="/xl/worksheets/sheet1.xml"/></Relationships>')
                z.writestr("xl/sharedStrings.xml", '<sst><si><r><t>Null </t></r><r><t>reading</t></r></si></sst>')
                z.writestr("xl/worksheets/sheet1.xml", '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetData><row r="1"><c r="A1" t="s"><v>0</v></c><c r="B1"><f t="shared" si="0" ref="B1:B2">100+200</f><v>999</v></c><c r="C1" t="inlineStr"><is><t>Not tested</t></is></c><c r="D1"><v>0</v></c></row><row r="2"><c r="B2"><f t="shared" si="0"/><v>998</v></c></row></sheetData></worksheet>')
            extract_book(source, root / "out")
            with (root / "out/01-Test_Sheet.csv").open() as f:
                rows = {r["cell"]: r for r in csv.DictReader(f)}
            self.assertEqual(rows["A1"]["value"], "Null reading")
            self.assertEqual(rows["B1"]["value"], "999")  # NOT recomputed as 300
            self.assertEqual(rows["B1"]["formula"], "100+200")
            self.assertIn('"si": "0"', rows["B2"]["formula_attributes"])
            self.assertEqual(rows["B2"]["formula"], "")
            self.assertEqual(rows["C1"]["value"], "Not tested")
            self.assertEqual(rows["D1"]["value"], "0")

if __name__ == "__main__":
    unittest.main()
