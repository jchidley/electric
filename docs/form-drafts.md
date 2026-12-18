# A4 IET-based house records and draft forms

The IET A4 **EIC, EICR, circuit details, test results and inspection schedules** are the basis of this record set. Shared evidence is held once in an editable master and rendered into both report types. Calculations retain their inputs/status separately from measured data.

## Outputs (private, Git-ignored)

- `private/forms/house-eic-a4-DRAFT.pdf` — initial-installation EIC preparation draft, **not retrospective certification**.
- `private/forms/house-eicr-a4-DRAFT.pdf` — periodic-inspection preparation draft, **no condition assessment**.
- `private/forms/house-record.json` — editable master, sources, status, missing fields, historical results and calculation.
- `private/forms/historical-results.csv` — 72 historical measurement/note rows with source sheet/row/date, raw reading, null and separately calculated raw-minus-null.
- `private/forms/manifest.json` — hashes of templates, master, CSV and generated PDFs.

Each PDF includes the original template pages and seven added evidence continuation pages. Every page is marked incomplete/unsigned/not for issue. Sideways schedule pages are normalised to landscape for readability.

## What was entered

Historical client details and inferred installation address (explicitly awaiting confirmation); nominal 230 V and reported 0.20 ohm Ze with qualification; three provisional historical groups (not verified CU circuit IDs); historical KT64DL identity; all historical point readings/notes in continuation tables; source provenance, instrument concerns, missing information and calculation caveats.

The nominal-voltage/Ze calculation is approximately 1.15 kA **estimated PEFC**, not a measured value, L–N PSC or the value to enter as established Ipf. No fault-current result has been entered in the forms' Ipf fields.

Neither garage proposals nor the assumed hob cable size were promoted to as-built schedule entries. Existing numbered sockets have not been invented into circuit numbers.

## What remains blank

Work scope/type and responsible designer/constructor; actual inspection/test dates; present inspection outcomes and tests; confirmed device/cable details; earthing selection; agreed scope/limitations; report assessment; signatures; next inspection interval. Blank means **not established**, not pass, zero or N/A. Historic resistance values have not been inserted into current-test cells.

## Regeneration

```bash
uv run --no-project --with pymupdf==2.0 python scripts/build_draft_forms.py
uv run --no-project --with pymupdf==2.0 python -m unittest discover -s tests
```

For a first run without an existing master, create **`private/form-identity.json`**
with the historical source identity (the following values are synthetic examples):

```json
{
  "client_name": "Example Client",
  "client_address": "Example correspondence address",
  "installation_address": "Example installation address"
}
```

This file is Git-ignored; retain it with the private backups and do not put real
identity values in source code. Missing or incomplete identity data stops initial
master creation. The existing historical source qualifications still apply.

The generator preserves an existing master JSON rather than replacing local edits. Original spreadsheet snapshots remain the source evidence; edits to the master do not change them. If extracted source data changes, reconcile the master explicitly rather than silently refreshing it. This generator deliberately refuses signatures, an overall assessment, issued status or promotion of historical readings to current results. It is not yet a complete current-test entry application.

## Source and permission limitations

The originals were downloaded from the [IET model-forms page](https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/model-forms/). Their published permission is framed around electrical contracting; permission for this private-use workflow has **not** been established. Keep working copies private and resolve permission before actual use or redistribution. No IET endorsement is claimed.

**Unresolved source conflict:** the downloaded A4 EICR visibly describes FI as advisory/not affecting the overall assessment, whereas ESF BPG4 issue 7.4 treats FI as affecting assessment. This is not merely a PDF text-extraction artefact: it is visible in the form. Do not silently choose a rule or issue a report using this discrepancy. Seek clarification from the publishers. No classification or overall-assessment logic is implemented.
