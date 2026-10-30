"""IET A4 template-backed evidence worksheets, not a redesign of the forms.

Only additive overlays: original page artwork, headings, tables, notes and
inspection checklists are retained. Shared schedules may repeat per board/batch.
Evidence qualifications accompany every populated value in an attached annex.
"""

import hashlib
import json
import textwrap
from collections import defaultdict
from pathlib import Path

import pymupdf as pdf

ROOT = Path(__file__).resolve().parents[1]
TEMPLATES = ROOT / "private/references"
RENDERER_VERSION = "iet-a4-overlay-1"
BLUE = (0.03, 0.18, 0.55)
RED = (0.65, 0.05, 0.05)
TEMPLATE_INFO = {
    "eic": (
        "iet-eic-a4.pdf",
        7,
        "52e19346ca61ad078a599468f54b14bf1811d5932d840ed3bccdfb72518cc6cb",
    ),
    "eicr": (
        "iet-eicr-a4.pdf",
        12,
        "e4f8956e5217793ed243f4335cb6ab04e415ad8cabb3e75c6d2881894929979e",
    ),
    "minor": (
        "iet-minor-a4.pdf",
        3,
        "8d2f9e45194e53579dbe7806df634356f42f26f0f518665abe8e37e8f6943cde",
    ),
}
# Exact column boundaries and row baselines, in the original schedule's
# landscape reading orientation. Units/headings remain printed by the IET.
CIRCUIT_COLUMNS = [
    ("circuit_number", 23, 55),
    ("description", 56, 275),
    ("wiring_code", 276, 308),
    ("reference_method", 309, 342),
    ("point_count", 343, 376),
    ("live_csa", 377, 418),
    ("cpc_csa", 419, 460),
    ("ocpd_standard", 461, 520),
    ("ocpd_type", 521, 553),
    ("ocpd_rating", 554, 589),
    ("breaking_capacity", 590, 623),
    ("max_zs", 624, 657),
    ("rcd_standard", 658, 717),
    ("rcd_type", 718, 751),
    ("rcd_idn", 752, 785),
    ("rcd_rating", 786, 819),
]
TEST_COLUMNS = [
    ("circuit_number", 25, 57),
    ("r1", 58, 89),
    ("rn", 90, 122),
    ("r2", 123, 156),
    ("r1r2", 157, 190),
    ("cpc_r2", 191, 225),
    ("ir_voltage", 226, 260),
    ("ir_ll", 261, 294),
    ("ir_le", 295, 328),
    ("polarity", 329, 362),
    ("zs", 363, 396),
    ("rcd_time", 397, 429),
    ("rcd_button", 430, 463),
    ("afdd_button", 464, 497),
    ("remarks", 498, 817),
]
CIRCUIT_TOPS = [
    292.28,
    308.29,
    323.30,
    339.31,
    355.32,
    371.33,
    387.34,
    403.35,
    418.36,
    433.37,
    449.38,
    465.39,
]
TEST_TOPS = [
    287.16,
    303.08,
    317.99,
    333.90,
    349.82,
    365.73,
    381.64,
    397.56,
    412.47,
    427.39,
    443.30,
    459.22,
]
# Main page text fields, zero-based page index and bounded empty writing areas.
MAIN_FIELDS = {
    "eic": {
        "client_name": (1, (215, 58, 550, 69)),
        "address": (1, (145, 96, 550, 111)),
        "scope": (1, (35, 170, 455, 204)),
        "nominal_voltage": (2, (375, 226, 427, 237)),
        "nominal_frequency": (2, (375, 237, 427, 248)),
        "ipf": (2, (382, 248, 427, 260)),
        "ze": (2, (375, 266, 427, 278)),
        "supply_device_standard": (2, (490, 228, 555, 239)),
        "supply_device_type": (2, (480, 239, 555, 250)),
        "supply_device_rating": (2, (510, 250, 551, 261)),
        "supply_device_capacity": (2, (530, 261, 551, 272)),
        "maximum_demand": (2, (290, 334, 357, 345)),
    },
    "eicr": {
        "client_name": (1, (64, 64, 555, 75)),
        "address": (1, (70, 165, 555, 177)),
        "occupier": (1, (75, 153, 555, 165)),
        "reason": (1, (35, 108, 555, 120)),
        "scope": (1, (35, 277, 555, 289)),
        "nominal_voltage": (2, (376, 148, 432, 159)),
        "nominal_frequency": (2, (376, 159, 432, 170)),
        "ipf": (2, (385, 170, 429, 182)),
        "ze": (2, (376, 188, 432, 200)),
        "supply_device_standard": (2, (495, 150, 557, 161)),
        "supply_device_type": (2, (480, 161, 557, 172)),
        "supply_device_rating": (2, (510, 172, 553, 183)),
        "supply_device_capacity": (2, (532, 183, 553, 194)),
        "maximum_demand": (2, (300, 262, 360, 273)),
    },
    "minor": {
        "client_name": (1, (114, 126, 345, 137)),
        "address": (1, (145, 139, 555, 150)),
        "work": (1, (150, 152, 555, 163)),
    },
}
MINOR_FIELDS = {
    "circuit_number": (76, 386, 136, 397),
    "reference_method": (470, 386, 555, 397),
    "live_csa": (120, 401, 190, 412),
    "cpc_csa": (270, 401, 315, 412),
    "ocpd_standard": (200, 416, 234, 427),
    "ocpd_type": (257, 416, 281, 427),
    "ocpd_rating": (308, 416, 319, 427),
    "breaking_capacity": (412, 416, 447, 427),
    "rcd_standard": (100, 431, 137, 442),
    "rcd_type": (160, 431, 185, 442),
    "rcd_rating": (215, 431, 242, 442),
    "rcd_idn": (417, 431, 427, 442),
    "rcd_delay": (519, 431, 541, 442),
    "afdd_standard": (100, 446, 138, 457),
    "afdd_rating": (167, 446, 184, 457),
    "spd_standard": (100, 461, 138, 472),
    "spd_type": (160, 461, 185, 472),
    "r1r2": (247, 510, 333, 522),
    "cpc_r2": (368, 510, 460, 522),
    "r1": (239, 525, 262, 537),
    "rn": (338, 525, 360, 537),
    "r2": (435, 525, 459, 537),
    "ir_voltage": (259, 540, 277, 551),
    "ir_ll": (336, 540, 359, 551),
    "ir_le": (436, 540, 460, 551),
    "zs": (399, 555, 461, 567),
    "rcd_time": (282, 570, 315, 582),
}


def open_template(kind, directory=TEMPLATES):
    if kind not in TEMPLATE_INFO:
        raise ValueError("Supported IET templates: eic, eicr, minor.")
    name, pages, expected = TEMPLATE_INFO[kind]
    path = Path(directory) / name
    if not path.is_file():
        raise ValueError(
            f"Missing private IET template {path}. Restore the reviewed A4 PDF; no substitute layout will be generated."
        )
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError(
            f"IET template changed: {name}. Review its version/layout before using these coordinates."
        )
    document = pdf.open(stream=raw, filetype="pdf")
    if len(document) != pages:
        raise ValueError("Unexpected IET template page count.")
    return document, expected


def canonical_page(template, index):
    """Original artwork, with only sideways schedules rotated for reading."""
    out = pdf.open()
    if index in (3, 4) and len(template) > 3:
        page = out.new_page(width=842, height=595.22)
        page.show_pdf_page(page.rect, template, index, rotate=90)
    else:
        out.insert_pdf(template, from_page=index, to_page=index)
    return out


def ascii_text(value):
    # Preserve full Unicode in embedded JSON; PDF's built-in Helvetica supports
    # Latin-1. Do not silently lose unsupported characters in printed values.
    text = str(value)
    try:
        text.encode("latin-1")
        return text
    except UnicodeEncodeError:
        return text.encode("ascii", "backslashreplace").decode()


def fit_text(page, rect, text, sizes=(8, 7, 6), align=0):
    text = ascii_text(text)
    for size in sizes:
        shape = page.new_shape()
        result = shape.insert_textbox(
            pdf.Rect(rect),
            text,
            fontsize=size,
            fontname="helv",
            color=BLUE,
            align=align,
        )
        if result >= 0:
            shape.commit()
            return True
    return False


class Projection:
    def __init__(self, snapshot):
        self.snapshot = snapshot
        self.cells = {
            (c["subject"]["id"], c["field"]["key"]): c for c in snapshot["cells"]
        }
        self.subjects = {s["id"]: s for s in snapshot["subjects"]}
        self.placements = []
        self.used = set()

    def cell_value(self, sid, key):
        cell = self.cells.get((sid, key))
        if not cell or not cell["evidence"]:
            return None
        # Never choose the latest observation automatically.
        if cell["status"] == "recorded" and cell["candidate_value"] is not None:
            return str(cell["candidate_value"])
        if cell["status"] == "not_applicable":
            return "N/A"
        return "See annex"

    def populate(self, page, sid, key, rect, logical_page, compact=False):
        value = self.cell_value(sid, key)
        if value is None:
            return
        self.used.add((sid, key))
        # Stars refer to dated provenance in annex, not footnotes indicating pass.
        text = value + "*"
        if not fit_text(page, rect, text, sizes=(7, 6, 5.5) if compact else (8, 7, 6)):
            text = "*"
            if not fit_text(page, rect, text, sizes=(6,)):
                raise ValueError(f"No room for evidence pointer at {key}.")
        self.placements.append(
            {
                "page": logical_page,
                "subject_id": sid,
                "field": key,
                "rect": list(rect),
                "text": text,
            }
        )

    def board_for(self, subject):
        parent = subject.get("parent_id")
        seen = set()
        while parent in self.subjects and parent not in seen:
            seen.add(parent)
            item = self.subjects[parent]
            if item["kind"] == "board":
                return item
            parent = item.get("parent_id")
        return None

    def schedule_batches(self):
        grouped = defaultdict(list)
        for subject in self.subjects.values():
            if subject["kind"] == "circuit":
                board = self.board_for(subject)
                grouped[board["id"] if board else None].append(subject)
        if not grouped:
            return [(None, [])]
        batches = []
        for board_id, subjects in grouped.items():
            for start in range(0, len(subjects), len(CIRCUIT_TOPS)):
                batches.append((board_id, subjects[start : start + len(CIRCUIT_TOPS)]))
        return batches


def annotation(page, text):
    # Tiny unused top margin only; never overwrite the IET page body.
    page.insert_text((12, 7), text, fontsize=6, color=RED)


def schedule_header(page, projection, board_id, kind, pageno):
    if board_id is None:
        fit_text(
            page,
            (
                110,
                67 if kind == "details" else 73,
                205,
                79 if kind == "details" else 85,
            ),
            "Not established*",
            sizes=(7,),
        )
        return
    if kind == "details":
        for key, rect in {
            "board_reference": (110, 67, 205, 79),
            "location": (251, 67, 345, 79),
            "supplied_from": (410, 67, 502, 79),
            "ocpd_standard": (191, 88, 266, 100),
            "ocpd_type": (290, 88, 323, 100),
            "ocpd_rating": (408, 88, 498, 100),
        }.items():
            projection.populate(page, board_id, key, rect, pageno)
    else:
        for key, rect in {
            "board_reference": (111, 73, 205, 85),
            "zdb": (240, 73, 327, 85),
            "ipf": (360, 73, 460, 85),
        }.items():
            projection.populate(page, board_id, key, rect, pageno)


def populate_schedule(page, projection, board_id, circuits, kind, pageno):
    schedule_header(page, projection, board_id, kind, pageno)
    columns = CIRCUIT_COLUMNS if kind == "details" else TEST_COLUMNS
    tops = CIRCUIT_TOPS if kind == "details" else TEST_TOPS
    for circuit, top in zip(circuits, tops, strict=False):
        sid = circuit["id"]
        for key, left, right in columns:
            rect = (left + 1, top + 1, right - 1, top + 14)
            if key == "description":
                label = circuit["label"] + f" [S{sid}]*"
                if not fit_text(page, rect, label, sizes=(7, 6, 5.5)):
                    fit_text(page, rect, f"S{sid}: description in annex*", sizes=(7,))
            elif key == "circuit_number" and not projection.cell_value(sid, key):
                # Evidence subject IDs never masquerade as actual circuit numbers.
                continue
            elif key == "remarks":
                refs = f"S{sid}: see dated evidence annex*"
                fit_text(page, rect, refs, sizes=(7,))
            else:
                projection.populate(page, sid, key, rect, pageno, compact=True)


def append_annex(document, projection, digest, template_hash):
    """Evidence supplement; all original IET worksheets precede it unchanged."""
    page = None
    y = 0

    def line(text, bold=False):
        nonlocal page, y
        chunks = textwrap.wrap(
            ascii_text(text), width=112, replace_whitespace=True
        ) or [""]
        for chunk in chunks:
            if page is None or y > 797:
                page = document.new_page(width=595.22, height=842)
                annotation(
                    page, "PARTIAL EVIDENCE ONLY - NOT FOR ISSUE - SUPPORTING ANNEX"
                )
                page.insert_text(
                    (25, 30),
                    "Evidence provenance and unresolved fields",
                    fontsize=12,
                    color=BLUE,
                )
                y = 50
            page.insert_text(
                (25, y),
                chunk,
                fontsize=8,
                fontname="hebo" if bold else "helv",
                color=BLUE,
            )
            y += 11
        y += 3

    snap = projection.snapshot
    line(
        "All filled values marked * are partial evidence, not certification or a new test event.",
        True,
    )
    line(
        f"Snapshot generated: {snap['generated_at']}; observed through: {snap['observed_through'] or 'unrestricted'}; recorded through: {snap['recorded_through'] or 'unrestricted'}."
    )
    line(
        "Different dates/methods are not combined into a single inspection. Blank means no supported entry, not pass, zero or N/A. No signatories or condition assessment have been entered."
    )
    line(
        "Actual circuit-number cells stay blank until the board designations are recorded. S identifiers in this annex are database subject IDs, not circuit numbers."
    )
    line(
        "Historical raw/lead-null/corrected-resistance entries are not relabelled as R1+R2 or Zs. Point observations are not automatically promoted to circuit maxima or complete ring tests."
    )
    line(
        "Multiple values, mixed states, missing-result states and oversized entries reference this annex instead of silently selecting or truncating a value."
    )
    if snap["form"] == "minor":
        line(
            "Minor Works requires a selected affected circuit. If the snapshot contains several circuits, separate original worksheet pages are retained for each, not one combined certificate. Applicability and work scope remain unassessed."
        )
    line(
        "No automatic checks or alterations to IET declarations, inspection outcomes, classification codes or certification dates. IET/ESF FI wording discrepancy remains unresolved. Private-use/reproduction terms require review before use or redistribution."
    )
    line(f"Renderer: {RENDERER_VERSION}; template SHA-256: {template_hash}")
    line(f"Attached snapshot.json SHA-256: {digest}")
    for subject in snap["subjects"]:
        cells = [
            c
            for c in snap["cells"]
            if c["subject"]["id"] == subject["id"]
            and (c["evidence"] or c["superseded_evidence"])
        ]
        if not cells and subject["kind"] not in ("circuit", "board"):
            continue
        line(
            f"S{subject['id']} - {subject['label']} ({subject['kind']}); provisional identity: {bool(subject['provisional'])}",
            True,
        )
        if not cells:
            line("No evidence recorded for this subject.")
        for cell in cells:
            key = cell["field"]["key"]
            line(f"{cell['field']['label']} [{key}] - {cell['status']}", True)
            for row in cell["evidence"] + cell["superseded_evidence"]:
                superseded = row in cell["superseded_evidence"]
                value = (
                    f"{row['value']} {row['unit']}".strip()
                    if row["state"] == "recorded"
                    else row["state"]
                )
                line(
                    f"E{row['id']}{' (corrected original)' if superseded else ''}: {value}; kind: {row['kind']}; observed: {row['observed_on'] or 'unknown'}; recorded: {row['recorded_at']}."
                )
                line("Source: " + row["source"])
                if row["method"]:
                    line("Method/inputs: " + row["method"])
                if row["qualification"]:
                    line("Qualification: " + row["qualification"])
                if row["instrument_id"]:
                    line(
                        f"Instrument subject S{row['instrument_id']}; not independently verified by this export."
                    )
            if (subject["id"], key) not in projection.used:
                line(
                    "Supplementary evidence only: no unambiguous direct entry in the selected worksheet."
                )
    line(
        "Unpopulated IET fields and checklist items remain visible on the original worksheets. This appendix lists evidence, not an exhaustive applicability or gaps determination."
    )


def render(snapshot, template_dir=TEMPLATES):
    kind = snapshot["form"]
    template, template_hash = open_template(kind, template_dir)
    projection = Projection(snapshot)
    document = pdf.open()
    page_origins = []
    installation = [s for s in snapshot["subjects"] if s["kind"] == "installation"]
    if len(installation) > 1:
        raise ValueError(
            "Select a single installation scope before producing an IET worksheet."
        )
    house = installation[0] if installation else None
    batches = projection.schedule_batches()
    circuits = [s for s in snapshot["subjects"] if s["kind"] == "circuit"]

    def add(index):
        copy = canonical_page(template, index)
        document.insert_pdf(copy)
        copy.close()
        page_origins.append({"output_page": len(document), "template_page": index + 1})
        page = document[-1]
        annotation(
            page,
            "PARTIAL EVIDENCE SNAPSHOT - NOT FOR ISSUE - * SEE DATED EVIDENCE ANNEX",
        )
        return page

    for index in range(len(template)):
        if kind in ("eic", "eicr") and index in (3, 4):
            if index == 4:
                continue
            for board_id, group in batches:
                page = add(3)
                populate_schedule(
                    page, projection, board_id, group, "details", len(document)
                )
                page = add(4)
                populate_schedule(
                    page, projection, board_id, group, "tests", len(document)
                )
            continue
        if kind == "minor" and index == 1:
            for circuit in circuits or [None]:
                page = add(index)
                if house:
                    for key, (pageindex, rect) in MAIN_FIELDS[kind].items():
                        if pageindex == index:
                            projection.populate(
                                page, house["id"], key, rect, len(document)
                            )
                if circuit:
                    sid = circuit["id"]
                    label = circuit["label"] + f" [S{sid}]*"
                    if not fit_text(page, (207, 386, 392, 397), label, sizes=(7, 6)):
                        fit_text(
                            page,
                            (207, 386, 392, 397),
                            f"Subject S{sid}; description in annex*",
                            sizes=(7,),
                        )
                    for key, rect in MINOR_FIELDS.items():
                        projection.populate(
                            page, sid, key, rect, len(document), compact=True
                        )
                    board = projection.board_for(circuit)
                    if board:
                        for key, rect in {
                            "board_reference": (104, 371, 255, 382),
                            "location": (345, 371, 560, 382),
                            "zdb": (395, 293, 463, 305),
                        }.items():
                            projection.populate(
                                page, board["id"], key, rect, len(document)
                            )
            continue
        page = add(index)
        if house:
            for key, (pageindex, rect) in MAIN_FIELDS[kind].items():
                if pageindex == index:
                    projection.populate(page, house["id"], key, rect, len(document))

    payload = json.dumps(snapshot, sort_keys=True, ensure_ascii=False).encode()
    digest = hashlib.sha256(payload).hexdigest()
    template_pages = len(document)
    append_annex(document, projection, digest, template_hash)
    manifest = {
        "renderer": RENDERER_VERSION,
        "template_sha256": template_hash,
        "snapshot_sha256": digest,
        "template_pages": page_origins,
        "template_page_count": template_pages,
        "placements": projection.placements,
        "layout": "Original IET page artwork; landscape schedules rotated without redesign; evidence-only overlays.",
    }
    document.embfile_add(
        "snapshot.json",
        payload,
        filename="snapshot.json",
        desc="Frozen evidence input; not an issued report",
    )
    document.embfile_add(
        "render-manifest.json",
        json.dumps(manifest, indent=2).encode(),
        filename="render-manifest.json",
    )
    document.set_metadata(
        {
            "title": f"IET A4 {kind.upper()} - partial evidence worksheet",
            "subject": "Not for issue; see dated evidence annex",
            "creator": RENDERER_VERSION,
        }
    )
    data = document.tobytes(garbage=4, deflate=True)
    document.close()
    template.close()
    return data, manifest


def save(snapshot, destination, template_dir=TEMPLATES):
    destination = Path(destination)
    if destination.exists():
        raise ValueError(
            "PDF already exists; use another output name to preserve earlier exports."
        )
    data, manifest = render(snapshot, template_dir)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("xb") as stream:
        stream.write(data)
    manifest["pdf_sha256"] = hashlib.sha256(data).hexdigest()
    destination.with_suffix(".manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n"
    )
    return manifest
