# Consolidation validation — 27 October 2026

Completed:
- Eight Windows source documents copied locally and independently SHA-256 compared against source-side PowerShell Get-FileHash results.
- Digital-garden page snapshot compared byte-for-byte with source.
- Nine archived sessions independently compared by SHA-256 with their source files.
- Seven workbooks extracted across 35 sheets (527,305 cell records, including formatted/empty cells). Originals retained; formulas not evaluated.
- One automated extraction regression test passed, covering rich shared strings, inline strings, cached values rather than recalculation, shared-formula metadata and zero preservation.
- Local Markdown links checked; git diff --check passed.
- Private paths confirmed Git-ignored; none tracked.
- Current IET A4 publisher pages and vendor pages read; A4 EIC/EICR and Electrical Safety First BPG4 issue 7.4 PDF text inspected. PDF extraction had font warnings affecting some symbols; no claim of full visual/form-layout verification.

Not performed:
- House inspection, electrical testing, instrument calibration/verification, source-measurement verification or report signing.
- Full normative A4/GN3 review, comprehensive market/open-source survey or product trials.
- Full semantic audit of all utility workbook entries or older variants.
- Retrieval of remote Google Sheets linked by the garden.
- Rust build/test suite: no Rust code changed; the known manifest reference to absent src/bin/garage_earthing.rs remains unresolved.
- Git commit, push or external publication.

Privacy: roughly 46 MB of private local evidence is present. These originals are deliberately outside version control; a clone is not a complete backup.
