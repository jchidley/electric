"""Extract local electrical evidence without recalculating spreadsheet formulas.
Run: uv run --no-project python scripts/consolidate_evidence.py
Originals are staged separately; this script never reads Windows directly.
"""
from pathlib import Path
import csv
import hashlib
import json
import xml.etree.ElementTree as ET
from zipfile import ZipFile

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private"
NS = {"s": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}
REL = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}id"

def extract_book(source, destination):
    destination.mkdir(parents=True, exist_ok=True)
    with ZipFile(source) as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            strings = ["".join(n.itertext()) for n in ET.fromstring(z.read("xl/sharedStrings.xml"))]
        rels = {n.attrib["Id"]: n.attrib["Target"] for n in ET.fromstring(z.read("xl/_rels/workbook.xml.rels"))}
        sheets = ET.fromstring(z.read("xl/workbook.xml")).find("s:sheets", NS)
        for index, sheet in enumerate(sheets, 1):
            target = rels[sheet.attrib[REL]]
            entry = target.lstrip("/") if target.startswith("/") else "xl/" + target
            rows = []
            for cell in ET.fromstring(z.read(entry)).findall(".//s:sheetData/s:row/s:c", NS):
                v = cell.find("s:v", NS)
                value = v.text if v is not None else ""
                if cell.get("t") == "s" and value:
                    value = strings[int(value)]
                elif cell.get("t") == "inlineStr":
                    value = "".join(cell.find("s:is", NS).itertext())
                formula = cell.find("s:f", NS)
                rows.append({"cell": cell.get("r"), "value": value,
                             "formula": formula.text or "" if formula is not None else "",
                             "formula_attributes": json.dumps(formula.attrib) if formula is not None else "",
                             "style": cell.get("s", ""), "type": cell.get("t", "")})
            name = "".join(c if c.isalnum() or c in " -_" else "_" for c in sheet.get("name"))
            with (destination / f"{index:02}-{name}.csv").open("w", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=["cell", "value", "formula", "formula_attributes", "style", "type"])
                writer.writeheader()
                writer.writerows(rows)

def main():
    if not (PRIVATE / "originals").exists():
        raise SystemExit("Missing private/originals: stage the source workbooks first.")
    for source in sorted((PRIVATE / "originals").glob("*.xlsx")):
        extract_book(source, PRIVATE / "extracted" / source.stem)
    for source in (PRIVATE / "originals").glob("*.docx"):
        with ZipFile(source) as z:
            tree = ET.fromstring(z.read("word/document.xml"))
            ns = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
            paragraphs = ["".join(n.itertext()) for n in tree.findall(".//w:body//w:p", ns)]
            (PRIVATE / "extracted" / (source.stem + ".txt")).write_text("\n".join(paragraphs))
    manifest = []
    for source in sorted((PRIVATE / "originals").iterdir()):
        if source.is_file():
            manifest.append({"file": source.name, "bytes": source.stat().st_size,
                             "sha256": hashlib.sha256(source.read_bytes()).hexdigest()})
    (PRIVATE / "checksums.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"Extracted workbooks and checksummed {len(manifest)} originals; formulas were NOT evaluated.")

if __name__ == "__main__":
    main()
