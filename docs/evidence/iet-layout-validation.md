# Original IET A4 worksheet validation

The app now renders the original private IET EIC (7 pages), EICR (12 pages) and Minor Works (3 pages) PDFs. SHA-256 pins in `electric_record/iet_pdf.py` reject changed originals. Original guidance and checklist pages are retained; schedules rotate for reading and repeat as needed.

## Checks completed

- 34 unit/integration tests passed, including 10 new template tests; no template skips on this machine.
- Pixel comparison of unpopulated main/checklist/guidance pages below the draft header against original artwork passed. Schedule placement is tested separately; this is not a claim of whole-output byte identity.
- Numbered schedule cells tested with synthetic values, board separation, 12-row overflow, Minor Works repetition, conflicting values, oversized text, embedded JSON integrity, changed-template rejection and no-overwrite behaviour.
- Main/Minor overlay rectangles checked against original alphanumeric labels. Visual inspection identified tight Minor Works label edges; coordinates corrected and regression check passed.
- Browser smoke passed on a disposable database: evidence entry, differing values, task creation, original-template PDF previews/downloads for all three families, evidence-detail view and mobile width.
- Inspected browser screenshots and rendered synthetic circuit/test/Minor Works pages. Synthetic evidence was never added to the live house database.
- Ruff check/format and `git diff --check` passed.

## Limits

Exactness means original worksheet artwork, headings, tables and columns, not an unmodified blank PDF. Evidence overlays, draft markers and an appended provenance annex are intentional additions. Some form fields remain unmapped, and full inspection checklist entry is not implemented. Historical point measurements are not promoted to fresh circuit tests. No declarations, inspection outcomes or signatures are generated.

Original reproduction terms remain unresolved for this intended use. No licence approval, compliance determination, electrical test or issued certificate is claimed. Existing FI-wording concerns remain unresolved.

See [app usage](../evidence-app.md) for commands and reproducibility details. Preserve exported PDFs and manifests because later renderers may adjust overlays while frozen evidence remains unchanged.
