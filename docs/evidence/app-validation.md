# Evidence-app validation — 27 October 2026

## Implemented and checked

- Local SQLite/browser evidence register, seeded from the existing private master.
- Live database: **77 subjects and 224 evidence items**, including all 72 historical measurement/note rows.
- Import repeated successfully without duplicate evidence.
- **24 automated tests passed** across existing extraction/form safeguards and the new domain/database/HTTP suite.
- Tested independent observation/recording cutoffs, unknown dates, preserved corrections, no latest-wins selection, zero versus missing, input validation, subject scope, instrument references, configuration-change warnings, frozen snapshots, task resolution and consistent backups.
- HTTP tests cover entry/export/snapshot routes, form-token/origin/Host controls and actionable invalid-filter errors.
- Ruff check and format check passed for new app modules, launcher, browser smoke and evidence tests.
- Browser smoke passed using headless Chromium on a **disposable database**: imported historical records, added synthetic evidence, displayed differing values, created a task, froze snapshots, generated print PDFs and checked a narrow mobile viewport.
- Visually inspected rendered home, evidence-entry and frozen snapshot screens and printed worksheet pages.
- Additional print regression caught collapsed gaps missing from PDFs; fixed frozen views to expand all fields/corrections, added a test and reran browser validation. PDF text confirmed follow-up gaps are now included.
- Live database integrity check returned **ok**; confirmed no synthetic browser-test evidence entered it.
- Initial consistent backup: `private/backups/evidence-initial-2026-10-27.sqlite3`.
- Initial frozen JSON/HTML: `private/snapshots/snapshot-000001.*`; HTML regenerated after the print fix without changing its frozen data.
- Database/backup paths confirmed Git-ignored; git diff --check passed.
- Temporary test servers shut down. No persistent server left running.

## Boundaries

This validates data-handling and UI behaviour, **not electrical readings, standards compliance, instrument fitness, sufficient inspection coverage or an issued report**.

The app's form-shaped mappings are a starter subset. Its printable worksheets are not the original IET PDF templates; existing template-overlay prototypes remain separate. Refer to `docs/evidence-app.md` for specific limitations.

No Rust code changed or Rust test suite run. No commit, push or external publication.
