# Consolidated evidence inventory

Captured 27 October 2026. Sources were copied, not moved or edited.

## Windows source documents

Base: `C:\Users\jackc\OneDrive\Documents\`.

| Source | Local snapshot | Classification / coverage |
|---|---|---|
| House Electrical Testing.xlsx | private/originals/House Electrical Testing.xlsx | Historical house measurements; all three sheets extracted |
| kt64dl.xlsx | private/originals/kt64dl.xlsx | Tester/reference/lead checks; Current and Archive sheets extracted |
| kewtech repair.docx | private/originals/kewtech repair.docx | Repair request; includes personal contact details; extracted privately |
| House/Utility - Gas Electric-Jack_Laptop.xlsx | private/originals/House--Utility - Gas Electric-Jack_Laptop.xlsx | Energy/load/PV planning; sheet structure and sample rows reviewed, not full calculation audit |
| House/Utility - Gas Electric v2.xlsx | private/originals/House--Utility - Gas Electric v2.xlsx | Older variant preserved and extracted; not semantically compared |
| House/Utility - Gas Electric-JackDesktop.xlsx | private/originals/House--Utility - Gas Electric-JackDesktop.xlsx | Older variant preserved and extracted; not semantically compared |
| House/Garage.xlsx | private/originals/House--Garage.xlsx | Sample rows concern construction quantities/costs, not electrical tests |
| House/Shed.xlsx | private/originals/House--Shed.xlsx | Sample rows concern dimensions/studs/prices, not electrical tests |

Adjacent provenance JSON files retain original Windows path and modification timestamp. Snapshot bytes were independently compared with source-side SHA-256 during validation. Original workbook formulas, styles and values remain in the XLSX; CSVs preserve cell addresses, raw/cached values, formula text and shared-formula attributes, **not a complete Excel rendering or recalculation**. Shared formula follower cells may have no formula text; do not treat that as absence of a formula.

## Digital garden

Source: `~/git/mkdocs-material-test/docs/2024-03-24-House-Electrics.md`.
Copy: `private/originals/2024-03-24-House-Electrics.md`; source commit recorded in `garden-provenance.json`.

This is historical research/planning, including a 25 mm² five-core / 50 m garage proposal, ducting, solar, batteries, consumer units and energy monitoring. It is not an as-built specification. Google Sheets links are retained in the source; **their remote contents were not fetched or consolidated**.

## Sessions

Nine prior electrical JSONL sessions were copied to `private/sessions/` from `~/.pi/agent/sessions/--home-jack-git-electric--/`. Several are overlapping forks/resumes, not independent corroboration. Checksums are in `private/session-checksums.json`.

Latest earlier discussion: session `01a16f2d-8f79-7004-a921-8407a65fbbfc`. It records reported Ze, tails and circuit lengths, plus PSC/PEFC and breaker discussions. Older sessions investigate cable sheathing, installation methods and the unresolved method-101 guide-table entry. Assistant statements are not authoritative standards evidence. The active consolidation session was not snapshotted while being written.

## Existing code

`src/bin/garage_supply.rs`, `src/bin/garage_earth.rs` and companion Markdown files predate this consolidation. Problems include a missing manifest target, hard-coded assumptions, broken output templating and misleading “Investment” labelling. No formulas were changed and no compliance claim is made.

## Public reference evidence

Private reference snapshots and PDFs are in `private/references/`; see [standards and tools](standards-and-tools.md) for public source pages. Full standards text was not obtained. Do not redistribute reference copies or reproduce IET forms/logos in a product without resolving their terms.
