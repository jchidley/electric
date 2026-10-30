"""Populate private A4 IET PDF working drafts; never issue or sign reports.
Run: uv run --no-project --with pymupdf python scripts/build_draft_forms.py
Requires previously consolidated originals, extracts and IET reference PDFs.
"""
from pathlib import Path
import csv
from datetime import datetime, timedelta
import hashlib
import json
import textwrap
import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
PRIVATE = ROOT / "private"
OUT = PRIVATE / "forms"
BLUE = (0, 0.15, 0.6)
RED = (0.7, 0, 0)
DATE = "2026-10-27"

def historical_rows():
    """Retain source labels/notes; deltas are calculations, not verified tests."""
    result = []
    for sheetfile in sorted((PRIVATE / "extracted/House Electrical Testing").glob("*.csv")):
        with sheetfile.open() as f:
            cells = {r["cell"]: r["value"] for r in csv.DictReader(f)}
        sheet = sheetfile.stem[3:]
        serial = float(cells["A1"])
        date = (datetime(1899, 12, 30) + timedelta(days=serial)).date().isoformat()
        baseline = float(cells["B2"])
        heading = ""
        for row in range(3, 43):
            label, value = cells.get(f"A{row}", ""), cells.get(f"B{row}", "")
            if label and not value.strip():
                heading = label
                continue
            if not value.strip():
                continue
            try:
                raw = float(value)
            except ValueError:
                raw = None
            location = (heading + " / " if heading else "") + (label or "Unlabelled point")
            result.append({
                "source": "House Electrical Testing.xlsx", "sheet": sheet,
                "source_row": row, "historical_date": date, "location": location,
                "source_column_heading": "R1 + R2",
                "raw_ohm": raw, "baseline_ohm": baseline,
                "calculated_raw_minus_baseline_ohm": round(raw-baseline, 6) if raw is not None else None,
                "note": cells.get(f"D{row}", "") if raw is not None else value,
                "status": "historical_unverified",
                "current_test_result": None,
            })
    return result

def load_identity():
    """Keep personal details out of publishable source and fail if unavailable."""
    path = PRIVATE / "form-identity.json"
    if not path.is_file():
        raise FileNotFoundError(
            f"Missing {path}. Create the private identity file as described in docs/form-drafts.md."
        )
    identity = json.loads(path.read_text())
    fields = ("client_name", "client_address", "installation_address")
    if not isinstance(identity, dict) or any(
        not isinstance(identity.get(field), str) or not identity[field].strip()
        for field in fields
    ):
        raise ValueError("Private form identity requires non-empty text for: " + ", ".join(fields))
    return identity

def write_master():
    path = OUT / "house-record.json"
    if path.exists():
        return json.loads(path.read_text())  # preserve explicit local edits
    identity = load_identity()
    record = {
        "schema_version": 1, "prepared_on": DATE,
        "status": "incomplete_unsigned_evidence_draft",
        "basis": "BS 7671:2018+A4:2026 IET EIC/EICR model forms",
        "client": {"name": identity["client_name"], "address": identity["client_address"],
                   "source": "kewtech repair.docx; current client/address not reconfirmed"},
        "installation": {"address": identity["installation_address"],
                         "address_status": "inferred_from_repair_letter_confirm_before_issue",
                         "use": "Domestic dwelling (reported)",
                         "supply": "Single-phase AC (reported)",
                         "nominal_voltage_v": 230,
                         "ze_reported_ohm": 0.2,
                         "ze_date": None,
                         "origin_ln_psc_ka": None,
                         "origin_measured_pefc_ka": None,
                         "earthing": "Originally apparently TN-S; current DNO arrangement unconfirmed",
                         "tails": "25 mm2, approx. 2-3 m (reported; not conductor verification)",
                         "maximum_demand": None},
        "eic": {"work_type": None, "work_extent": None, "design_date": None,
                "construction_date": None, "initial_verification_date": None,
                "design_signatory": None, "construction_signatory": None,
                "inspection_signatory": None},
        "eicr": {"reason": "Collate existing house records and prepare for whole-house periodic inspection",
                 "inspection_dates": None, "agreed_scope": None, "agreed_limitations": None,
                 "overall_assessment": None, "inspection_signatory": None,
                 "authoriser": None, "next_inspection": None},
        "instrument": {"historical_model": "Kewtech KT64DL", "serial": "8246082",
                       "source": "kewtech repair.docx",
                       "current_test_instrument": None,
                       "repair_completion": None, "verification_status": None},
        "provisional_groups": [
            {"id": "H-G", "description": "Garage (historical group, not CU circuit ID)", "sheet": "Garage"},
            {"id": "H-D", "description": "Downstairs sockets (historical group)", "sheet": "Down Sockets"},
            {"id": "H-U", "description": "Upstairs sockets (historical group)", "sheet": "Up Sockets"},
        ],
        "historical_results": historical_rows(),
        "calculations": [{"id": "CALC-01", "expression": "230 / 0.2",
                          "result": 1150, "unit": "A",
                          "meaning": "Illustrative origin PEFC using nominal voltage and reported Ze",
                          "status": "calculated_not_measured", "use_in_ipf_field": False}],
        "issuance_blocks": [
            "No work scope/design/construction/initial verification established for an EIC.",
            "No current inspection, tests, agreed scope or inspector assessment for an EICR.",
            "Address inferred from historical repair letter; confirm installation identity.",
            "Instrument repair/verification outcome unknown.",
            "IET EICR FI wording conflicts with ESF BPG4 issue 7.4; resolve with publisher.",
            "IET private-use/form reproduction permission not established; no redistribution.",
        ],
    }
    path.write_text(json.dumps(record, indent=2) + "\n")
    return record

def validate(record):
    if record["status"] != "incomplete_unsigned_evidence_draft":
        raise ValueError("This generator only supports incomplete, unsigned drafts.")
    for section, keys in {
        "eic": ["design_signatory", "construction_signatory", "inspection_signatory"],
        "eicr": ["inspection_signatory", "authoriser", "overall_assessment"]
    }.items():
        if any(record[section][k] is not None for k in keys):
            raise ValueError("Signed/assessed records are outside this evidence-draft generator.")
    if any(r["current_test_result"] is not None for r in record["historical_results"]):
        raise ValueError("Do not promote historical readings to current test results.")

def put(page, x, y, text, size=8, color=BLUE):
    page.insert_text((x, y), text, fontsize=size, color=color)

def box(page, rect, text, size=8, color=BLUE):
    result = page.insert_textbox(pdf.Rect(rect), text, fontsize=size, color=color)
    if result < 0:
        raise ValueError(f"Text does not fit: {text[:70]}")

def appendix(doc, title, lines):
    page = doc.new_page()
    put(page, 30, 40, title, 13)
    y = 65
    for line in lines:
        for part in textwrap.wrap(line, width=103) or [""]:
            if y > 790:
                page = doc.new_page()
                put(page, 30, 40, title + " (continued)", 12)
                y = 65
            put(page, 30, y, part, 9)
            y += 13
        y += 5

def historical_appendices(doc, record):
    for group in record["provisional_groups"]:
        rows = [r for r in record["historical_results"] if r["sheet"] == group["sheet"]]
        page = None
        for i, row in enumerate(rows):
            if i % 20 == 0:
                page = doc.new_page(width=842, height=595)
                put(page, 25, 35, group["id"] + ": " + group["description"], 13)
                put(page, 25, 52, "HISTORICAL ONLY - not current EIC/EICR test results. Null correction is a calculation.", 9, RED)
                put(page, 25, 68, "Source: House Electrical Testing.xlsx / " + group["sheet"] + "; date " + row["historical_date"], 9)
                put(page, 25, 88, "Row / location", 9)
                put(page, 480, 88, "Raw ohm", 9)
                put(page, 550, 88, "Null ohm", 9)
                put(page, 620, 88, "Raw-null ohm", 9)
                put(page, 715, 88, "Source note", 9)
            y = 110 + (i % 20)*21
            label = f'{row["source_row"]}: {row["location"]}'
            box(page, (25,y-9,470,y+12), label, 7)
            for x, key in [(480,"raw_ohm"),(550,"baseline_ohm"),(620,"calculated_raw_minus_baseline_ohm")]:
                val=row[key]
                put(page,x,y,"--" if val is None else f"{val:.2f}",8)
            box(page,(715,y-9,818,y+12),row["note"] or "--",7)

def build(kind, record):
    source = pdf.open(PRIVATE / f"references/iet-{kind}-a4.pdf")
    doc = pdf.open()
    for i, page in enumerate(source):
        if i in (3,4):  # printed sideways schedule pages: normalise to landscape
            dest = doc.new_page(width=842, height=595.22)
            dest.show_pdf_page(dest.rect, source, i, rotate=90)
        else:
            doc.insert_pdf(source, from_page=i, to_page=i)
    client=record["client"]
    address=record["installation"]["address"]
    first=doc[1]
    if kind=="eic":
        put(first,220,65,client["name"]+" (historical record)",8)
        put(first,145,104,address+" [identity to confirm]",8)
        box(first,(35,168,455,205),
            "Evidence-preparation draft only. No new installation/addition/alteration scope established. "
            "No design, construction or initial verification certified. See attached evidence sheets.",9)
        put(doc[2],375,232,"230*",8)
        put(doc[2],376,272,"0.20*",8)
        put(doc[2],28,762,"Historical records only; no current inspection. See evidence continuation sheets.",8)
    else:
        put(first,65,71,client["name"]+" (historical record)",8)
        put(first,70,82,address+" [identity to confirm]",8)
        put(first,35,115,record["eicr"]["reason"],8)
        put(first,70,173,address+" [inferred; confirm]",8)
        put(first,35,281,"Records reviewed only; NO current on-site inspection or testing performed.",8)
        put(first,35,310,"No inspection scope/limitations agreed; these are not inspector-agreed limitations.",8)
        put(first,35,414,"Historical evidence only. See continuation sheets for provenance and missing information.",8)
        put(first,265,554,"NOT ASSESSED; no report issued.",8,RED)
        put(first,360,196,"Domestic dwelling (reported)",8)
        put(doc[2],378,154,"230*",8)
        put(doc[2],377,195,"0.20*",8)
        put(doc[2],285,57,"7 evidence pages; see appendix. No current tests.",7)
        put(doc[2],90,599,"No current coded observations. Historical notes are in the appendix.",8)
        put(doc[2],90,743,"No codes assigned; FI source discrepancy requires clarification.",8)
    # Both PDFs share identical generic circuit/test schedules.
    circuits=doc[3]
    put(circuits,110,73,"UNVERIFIED",8)
    put(circuits,260,73,"Not established",8)
    box(circuits,(530,53,810,130),
        "Provisional source groups only, NOT verified circuit numbers. "
        "Cable sizes, protective devices, topology and point counts remain unconfirmed.",9)
    tests=doc[4]
    put(tests,110,73,"UNVERIFIED",8)
    put(tests,590,74,"KT64DL 8246082 (historical only)",7)
    for i,group in enumerate(record["provisional_groups"]):
        put(circuits,26,320+i*16,group["id"],7)
        put(circuits,59,320+i*16,group["description"].split(" (")[0],8)
        # Schedule rows and remarks are populated, electrical-result cells stay blank.
        put(tests,26,313+i*16,group["id"],7)
        box(tests,(510,306+i*16,813,318+i*16),
            "No current tests; historical " + group["sheet"] + " data in appendix.",7)
    appendix(doc, "Evidence continuation - identity, supply and instrument", [
        f"Prepared {record['prepared_on']}. This date is NOT an inspection, construction or installation date.",
        "Client: "+client["name"]+". "+client["source"]+".",
        "Installation address: "+address+". Inferred from sender address, not confirmed installation identity.",
        "Domestic dwelling and single-phase AC are reported, not freshly inspected.",
        "* Supply entries: 230 V is nominal, not a measured supply voltage. Ze 0.20 ohm is user-reported at supplier terminals; test date and original result absent. NOT new EIC/EICR test results.",
        "Earthing: "+record["installation"]["earthing"]+". No earthing box selected.",
        "Tails: "+record["installation"]["tails"]+". Largest breaker reportedly B32; not mapped to a circuit.",
        "Origin L-N PSC and measured PEFC are missing. Ipf is intentionally blank.",
        "CALC-01: 230 V / 0.20 ohm = 1150 A = 1.15 kA estimated PEFC only; not measured, not L-N PSC, not an established maximum PFC.",
        "Hob discussed assuming 6 mm2 and 5-6 m to switch; neither verified nor assigned to an actual circuit.",
        "Garage plans conflict: garden 50 m / 25 mm2 five-core; later discussion about 40 m / 16 mm2; calculator default 45 m. No plan promoted to as-built fact.",
        "Historical instrument: Kewtech KT64DL serial 8246082. Repair request reports resistance drift/frequent nulling. Repair completion and present verification are unknown.",
        "Instrument reference-resistor and insulation checks in kt64dl.xlsx are not tests of house circuits.",
        "The EIC is a preparation template only, not retrospective certification of the existing house. Signatory/declaration fields and next-inspection fields are intentionally blank.",
        "For the EICR, no current inspection scope has been agreed and no overall condition judgement or classifications have been made."
    ])
    historical_appendices(doc,record)
    appendix(doc,"Evidence continuation - gaps, calculations and issue controls", [
        *record["issuance_blocks"],
        "Historical rows preserve location labels and notes. Raw-minus-null calculations do not establish test setup, ring integrity, Zs, PSC or present safety.",
        "House workbook voltage drop uses adjusted resistance / (2 + 2/3), whereas power loss uses unconverted adjusted resistance * current squared. Example downstairs row 5: 3 V at 32 A but 256 W; these are inconsistent for the same supply path (3*32=96 W). Do not use those derived columns for acceptance.",
        "The workbook column labelled mOhm/m appears to calculate a length, not resistance per metre. Ring topology/conductor assumptions must be reconstructed before using it.",
        "Required: confirm installation identity, circuit inventory, earthing/bonding, device details, previous reports, work history and other sources; inspect and test applicable items using suitable verified instruments and a competent person.",
        "Current continuity/ring tests, insulation resistance, polarity, Zs/disconnection, RCD and functional checks are absent. Blank cells do NOT mean pass, zero, N/A or an EICR FI classification.",
        "The downloaded IET EICR describes FI as advisory. ESF BPG4 issue 7.4 treats FI differently for overall assessment. Preserve the source conflict; seek publisher clarification before issuance. No automatic assessment rule is implemented.",
        "Private master: private/forms/house-record.json; all historical rows: historical-results.csv. Original XLSX files and extracted formula metadata: private/originals and private/extracted.",
        "Digital-garden, utility workbook and session evidence is historical planning/context, not certificates or verified as-built data.",
        "IET form permission is framed around electrical contracting. These private working copies are not distributed or represented as endorsed; resolve permission for intended use before use/publication."
    ])
    for number,page in enumerate(doc,1):
        # Use margins; no signatures, dates of testing or assessment marks generated.
        page.draw_rect(pdf.Rect(0,0,page.rect.width,8),color=None,fill=(1,0.94,0.94))
        put(page,12,6,"INCOMPLETE UNSIGNED DRAFT - HISTORICAL EVIDENCE ONLY - NOT FOR ISSUE",6,RED)
        if number not in (4, 5):  # preserve tightly packed original schedule footnotes
            put(page,15,page.rect.height-5,f"Prepared {record['prepared_on']} | evidence draft | page {number}/{len(doc)}",6,RED)
    path=OUT/f"house-{kind}-a4-DRAFT.pdf"
    doc.save(path,garbage=4,deflate=True)
    return path

def main():
    OUT.mkdir(parents=True,exist_ok=True)
    record=write_master()
    validate(record)
    rows=record["historical_results"]
    with (OUT/"historical-results.csv").open("w",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    outputs=[build(kind,record) for kind in ("eic","eicr")]
    manifest={"generator":"scripts/build_draft_forms.py","prepared_on":record["prepared_on"],
              "files":{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest()
                       for p in [OUT/"house-record.json",OUT/"historical-results.csv",*outputs]},
              "templates":{p.name:hashlib.sha256(p.read_bytes()).hexdigest()
                           for p in (PRIVATE/"references").glob("iet-*-a4.pdf")}}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
    print(f"Generated two unsigned drafts; {len(rows)} historical rows. No current test results or signatures.")

if __name__=="__main__":
    main()
