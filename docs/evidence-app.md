# Local house electrical evidence app

A single-user browser app for dated, partial evidence—not a certification system. SQLite stores the evidence; PyMuPDF renders the original IET PDF worksheets. No cloud account or database server is needed.

## Start

From `/home/jack/git/electric`:

```bash
uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py serve
```

Open **http://127.0.0.1:8765**. Ctrl+C stops it. Use `serve --port 8766` if needed. No persistent server is started automatically.

The live database is `private/evidence.sqlite3`: 77 subjects and 224 evidence items, including all 72 historical measurement/note rows. Historical circuit groups are provisional, not verified circuit numbers.

To initialise a restored private collection:

```bash
uv run --no-project python scripts/evidence_app.py init
```

The same source imports idempotently; changed source bytes require explicit reconciliation. A source-code clone does not contain private evidence or templates.

## Review and edit the installation

The home page is now **Installation record**, showing only populated property/supply details, boards, instruments and circuit groups. There is no missing-field backlog.

- **Edit** opens the existing values together in a prefilled form. **Save changes** appends corrections automatically, retaining the source, observation date, method and earlier versions. Unchanged values create no new evidence.
- An optional reason explains the change. This corrects a record; it does not claim a new test or verify the installation identity.
- All values in a save are validated and saved atomically. Stale corrections are rejected: reload the form before retrying.
- Multiple candidate values remain separate; editing one never silently removes the others.
- **Historical tests** shows the 72 imported locations in tables grouped by circuit group and observation date. **Correct this entry** edits the recorded values together; **Record new test** opens the separate new-observation form.
- Calculated entries are not automatically recalculated when raw inputs change. Review their method/inputs together.
- Source notes and previous versions sit behind expandable details. The address source identifies the repair-letter import chain; other unlinked imported context is explicitly described as such.
- Blank worksheet fields are opt-in on the separate **Worksheets** page, not tasks you must complete. Existing frozen snapshots and PDFs are unchanged.
- The new editor currently corrects recorded values. New observations, metadata corrections and unavailable-state changes still use the detailed evidence-entry workflow. Subject renaming/reconciliation is not implemented.

## Worksheet and new-observation workflow

1. Register installation, board, circuit and point identities under **Subjects**.
2. **Add evidence** with subject, field, kind, observation date, value, source, method and qualifications. Record unavailable states with reasons.
3. In **Worksheets**, choose EIC, EICR or Minor Works, scope and optional independent observation/recording cutoffs.
4. **Plan follow-up** for missing information; later link resolution evidence. Task closure is not a safety verdict.
5. **Freeze this snapshot**. The saved view previews actual IET PDF pages with page navigation.
6. Use **Open / download exact IET PDF** to print. Do not print the browser preview as the worksheet. JSON and supplementary evidence/gap views remain available.

## Original IET layout

The PDF uses the original IET A4 EIC, EICR or Minor Works pages, not a recreated HTML layout. Original headings, numbered columns, tables, inspection checklists, declarations and guidance remain intact. Sideways schedules are rotated for reading. Paired circuit/test schedules repeat by board and every 12 circuits; Minor Works repeats its worksheet per selected circuit.

Additions are bounded evidence text, a small top-margin **PARTIAL EVIDENCE SNAPSHOT — NOT FOR ISSUE** marker, and a dated evidence annex. Populated values carry an asterisk referring to the annex. Embedded attachments preserve snapshot JSON and a render manifest.

- Dedicated atomic fields map to individual columns; legacy combined notes are not parsed into them.
- Differing values, unavailable states and oversized text use annex pointers rather than invented selections or silent truncation.
- Unsupported/unrecorded fields stay blank, not pass or N/A. Full inspection checklist artwork is present; structured item-by-item checklist entry is not implemented.
- No automatic Ze→Zdb, PSC→maximum PFC, point reading→circuit maximum, or corrected resistance→R1+R2 conversion.
- No automatic signatures, certification dates, overall assessments or inspection codes.
- Circuit-only scopes exclude parent installation/board evidence. Select installation scope to include those details.
- Earlier `private/forms/*DRAFT.pdf` prototypes remain separate and are not refreshed.

Original templates must exist in `private/references/` as `iet-eic-a4.pdf`, `iet-eicr-a4.pdf` and `iet-minor-a4.pdf`. Hashes are pinned in `electric_record/iet_pdf.py`; missing/changed templates fail explicitly. Templates are not committed.

**Terms caveat:** IET reproduction terms still need review for this intended use. Original terms pages are retained. This implementation does not establish permission or issue certificates. The documented IET/ESF FI-wording discrepancy remains unresolved; no classification logic depends on it.

## Evidence semantics and limits

- Observation date and automatic UTC recording timestamp are independent. Cutoffs are inclusive; unknown observation dates remain visible and flagged.
- Dates are day-granular; uncertain ranges and precise test times are not modelled.
- Fresh evidence is appended, never silently substituted. Corrections explicitly link the same subject/field and retain originals. Past knowledge views preserve the pre-correction evidence.
- Differing values are `multiple_values`, not automatically contradictions or failures. A single candidate is still qualified evidence.
- Missing states require reasons and cannot also hold numeric values. Measurements require date, source and method; missing instrument association is flagged rather than blocking partial evidence.
- Numeric decimal text is preserved with registry-defined units. No NaN, infinity or negative numeric entries; no interval/comparator model yet.
- Historical readings do not become fresh tests. Calculations retain method/input text but have no general dependency graph.
- Gap counts concern registered subjects and mapped fields only, not completeness or safety scores.
- Configuration warnings currently apply to the same subject, not inferred upstream/downstream effects.
- Instrument subjects are independent; circuit scope does not include their separate assurance records automatically.
- No automatic inventory reconciliation, attachment upload, instrument download, normative rule engine, electronic signing or work-package responsibility model.

SQLite triggers prevent ordinary updates/deletions of evidence and snapshots; this is not tamper-proof against filesystem/database administrators.

## Export and backup

```bash
uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py snapshot --form eicr
uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py snapshot --form eic --observed-through 2022-04-16
uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py snapshot --form minor --scope-id 3
uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py pdf 1 --output private/snapshots/existing-snapshot-iet.pdf
uv run --no-project python scripts/evidence_app.py backup private/backups/evidence-new.sqlite3
```

Snapshot exports include PDF, manifest JSON, frozen JSON and supplementary HTML under `private/snapshots/`. SQLite freezes JSON with a SHA-256 check. Retain the exported PDF for exact rendered bytes; later renderers may change overlays. PDF and backup destinations must not already exist.

Database backup does not include originals. Separately back up private originals, extracts, references, form sources and exports. No automatic backup schedule exists.

The unauthenticated server binds only to `127.0.0.1`, validates Host/origin/form tokens and disallows framing/scripts. Use only on a trusted local machine; do not expose through a tunnel or public proxy. Private evidence is Git-ignored.

## Code and validation

- `electric_record/domain.py` and `iet_fields.py`: evidence invariants and field definitions.
- `electric_record/record.py`: append-only store, corrections, imports, snapshots and tasks.
- `electric_record/iet_pdf.py`: pinned templates, evidence overlays and annex.
- `electric_record/views.py` and `web.py`: evidence UI and actual-PDF previews.
- `scripts/evidence_app.py`: launcher, import, export and backup.

```bash
uv run --no-project --with pymupdf==2.0 python -m unittest discover -s tests -v
uvx ruff check electric_record scripts/evidence_app.py scripts/smoke_evidence_browser.py tests/test_evidence_record.py tests/test_iet_pdf.py
uv run --no-project --with playwright --with pymupdf==2.0 python scripts/smoke_evidence_browser.py
```

Template tests explicitly skip without private original PDFs. Browser validation requires cached Playwright Chromium, uses a disposable database and shuts down its server. Chromium is not an app runtime dependency. See [IET layout validation](evidence/iet-layout-validation.md).
