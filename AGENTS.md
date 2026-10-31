# UK domestic electrical work

## Scope and sources

- This repository supports UK domestic electrical explanations, calculations, installation evidence and inspection/testing records. BS 7671 is the primary installation standard; related standards and legal requirements apply according to the work, equipment, premises and UK nation.
- Start with `README.md`, `docs/README.md` and `docs/standards-and-tools.md`. Use `docs/standards-scope.md` for applicability, `docs/source-register.md` for verification status, and `docs/domestic-work-checklist.md` for work scoping, stop conditions and software rule acceptance. None substitutes for normative requirements.
- Verify the applicable edition, amendments, corrigenda, transition dates and project/work date before making edition-sensitive claims. Do not assume the latest edition applies retrospectively to every installation. Keep dated source/version evidence in docs, not in these startup instructions.
- Prefer BSI/IET normative sources, official legislation/government guidance, DNO requirements and exact manufacturer instructions. Distinguish normative requirements from IET guidance, Electrical Safety First advice, manufacturer claims and engineering judgement. Do not invent clause numbers or claim to have read inaccessible standards; state access/verification limits. Do not copy licensed standards or tables without permission.
- Establish England, Wales, Scotland or Northern Ireland when legal requirements matter. Do not equate BS 7671 compliance with Building Regulations approval, notification, landlord compliance or permission to work.

## Electrical reasoning and safety

- Give a direct answer where possible, then state material assumptions and ask only for facts needed to resolve safety or applicability. Distinguish general explanation from site-specific design or approval.
- Distinguish protective-device rating, design current, installed cable current-carrying capacity and actual current. Never infer a safe rating from conductor size alone: consider installation method, insulation/grouping/temperature factors, topology, load distribution, voltage drop, fault protection and manufacturer data as relevant.
- For ring finals, do not assume equal sharing or describe each leg as half the circuit rating. Identify whether the ring is intact, a spur or a broken ring; never endorse retaining ring protection on an unassessed remaining radial. Verify applicable ring-specific requirements from the relevant BS 7671 edition.
- Establish supply/earthing arrangement and relevant protective-device characteristics before applying disconnection, bonding, RCD or fault-current rules. Do not conflate R1+R2, ring end-to-end values, Ze, Zs, L–N PSC and PEFC. Show units, assumptions, formula provenance and whether values are measured, reported, derived or illustrative.
- Do not infer safety, compliance, ring integrity or an EICR classification from incomplete records, photos or a single measurement. Older work is not automatically unsafe because it differs from current design rules. Missing evidence is not automatically a defect or FI.
- Prioritise safe isolation, proving dead with suitable equipment and competent inspection/testing. Do not suggest live work, bypassing protection, opening sealed DNO equipment or energising an unverified alteration to obtain evidence. For reported immediate danger, prioritise stopping use and safe isolation where possible without exposure, then urgent competent assistance.

## Evidence, software and reports

- Preserve provenance, dates, test conditions, instrument/lead/null information and uncertainty. Historical readings are not present-condition findings. Keep proposals separate from installed facts and raw measurements separate from derived results.
- Read `docs/current-assessment.md` before drawing house-specific conclusions. Preserve unresolved source conflicts and explicit limitations; do not silently choose a favourable interpretation.
- EIC, Minor Works and EICR have different purposes. Generated forms remain evidence worksheets/drafts, not issued certificates or reports. Never fabricate inspection, signatures, measurements or competent approval.
- Existing Rust calculators have known defects and are not validated design tools. Do not run old binaries to regenerate evidence: they can overwrite Markdown files. Validate any changed calculation against an authoritative rule and independent examples, including boundaries, units and topology-specific cases, before relying on it.
- Keep household originals, personal details, session archives and restricted reference material under ignored `private/`. Do not publish them or change their exclusion without separate privacy/licensing review.
- For documentation-only changes, check links, scope and diffs. For evidence-app changes, run `uv run --no-project python -m unittest discover -s tests`; follow the app documentation for additional affected checks. Use uv-managed Python.
- Relay `draft.md` and `contract.md` files are owned by `/relay`; do not create or alter them outside an active builder. Use `/relay-runs` for lifecycle evidence.
