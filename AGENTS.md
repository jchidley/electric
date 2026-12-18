# UK domestic electrical work

## Sources and scope

- Read on demand: `docs/current-assessment.md` before house-specific claims; `docs/standards-and-tools.md`, `docs/standards-scope.md` and `docs/source-register.md` before edition, legal or applicability claims; `docs/domestic-work-checklist.md` before electrical Q&A, safety advice, scoping or calculation changes; `docs/evidence-app.md` for evidence-app work.
- Verify edition, amendments, corrigenda, transition dates and work date before edition-sensitive claims; keep dated source/edition evidence in docs, not `AGENTS.md`.
- Prefer BSI/IET normative sources, official legislation/DNO rules and exact manufacturer instructions; distinguish them from guidance (IET OSG/GN3, ESF), repo docs and engineering judgement. Never invent clause numbers, claim to have read inaccessible standards, or copy licensed standards/tables without permission; state verification limits.
- Establish England, Wales, Scotland or Northern Ireland when law matters; BS 7671 compliance is not Building Regulations approval, notification, landlord compliance or permission to work.

## Evidence, software and checks

- Preserve provenance, assumptions, units, dates, test conditions, instrument/lead/null details and uncertainty; keep measured, reported, derived, illustrative, historical and proposed values distinct.
- Never infer safety, compliance, ring integrity or an EICR code from incomplete records, photos, a single reading, missing evidence (not automatically FI) or differences from newer editions. Preserve unresolved source conflicts and explicit limitations; do not silently choose a favourable interpretation.
- Generated forms remain evidence worksheets/drafts, not issued certificates or site-specific design/approval; never fabricate inspection, signatures, measurements or competent sign-off.
- Existing Rust calculators have known defects and are not validated design tools. Do not run old binaries to regenerate evidence: they can overwrite Markdown files. Follow `docs/domestic-work-checklist.md` (Software rule acceptance) before relying on any new or changed calculation.
- Keep household originals, personal details, session archives and restricted reference material under ignored `private/`; do not publish them or change their exclusion without separate privacy/licensing review.
- For evidence-app changes, run `uv run --no-project --with pymupdf==2.0 python -m unittest discover -s tests`; see `docs/evidence-app.md` for ruff and Playwright smoke checks.
