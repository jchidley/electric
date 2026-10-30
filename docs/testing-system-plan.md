# Whole-house testing system proposal

**Original proposal, now partially implemented:** see [the working evidence app](evidence-app.md). The first version provides dated evidence capture, partial form-shaped views, tasks and frozen snapshots. It does not implement a compliance rule engine or issued certificates.

## Smallest useful scope

An offline-first **house electrical evidence register**, not an automatic “BS 7671 compliant” badge:
1. Inventory of installation → boards → circuits → test points, with durable identifiers.
2. Immutable original files, provenance and dated inspection/test events.
3. Explicit separation of reported facts, measured results, calculations, proposed work and inspector assessments.
4. A completeness/gap report and exports for a competent inspector's selected A4 reporting workflow.

Keep the historical calculator separate. Do not convert old rows into fresh tests or infer missing zeros/passes.

## Required record groups

| Group | Minimum content |
|---|---|
| Installation | Purpose/use, sources and modes, earthing arrangement with source/status, supply/service details, origin measurements, earthing/bonding, previous reports |
| Board/circuit | IDs, labels/purpose, topology, load, conductor/CPC sizes and materials, cable/installation method, device make/model/standard/rating/curve/breaking capacity, RCD type/IΔn, relevant SPD/AFDD, alternative-source associations |
| Inspection event | Dates/person/competence, scope, extent/sampling and agreed/operational limitations, reference edition and guidance versions |
| Instrument | Model/serial, repair and assurance evidence, verification dates, lead set, null checks before/after where relevant, supported test capabilities |
| Measurement | Circuit/test-point ID, test type, raw value/unit, method/test configuration/test voltage or current, measured supply voltage where relevant, timestamp/operator/instrument, correction/null as a separate value, provenance |
| Calculation | Input measurement IDs, explicit assumptions, temperature/voltage basis, source/version for limits/device data, formula/rule version, result with units; never overwrite raw values |
| Observation | Evidence links, location, description, proposed/confirmed classification and rationale, inspector approval, action/notification/retest evidence |
| Report | Type EIC/EICR/Minor Works, edition, scope, schedules, departures/limitations, signatures, revision history and next inspection recommendation |

Use distinct states: **not recorded, not tested, inaccessible, not applicable (with reason), recorded, verified**. Do not default unknowns to zero, N/A or pass.

Retain shared-formula metadata and workbook originals. Data normalisation requires a human-reviewed mapping of old ring-test arrangements, nulls, units and numbered socket locations.

## Staged delivery

### 1. Evidence baseline — completed in this change
Preserve local originals, extract cells without executing formulas, document source identity, current standards evidence and limitations. No certification output.

### 2. Inventory and data entry — next implementation
Start with one real board and its circuit schedule. A small local database (e.g. SQLite) plus CSV/JSON exports is sufficient; no cloud accounts, mobile sync or general multi-client platform initially. Reconcile circuit labels, changes since 2022 and which systems actually exist.

### 3. Test capture and review
Build manual entry first. Mandatory units, method and instrument links; no automatic instrument download until the KT64DL's protocol, result semantics and supported tests are confirmed. Identify instrument fitness/capability gaps before planning tests; ownership of an older tester does not itself prove it is unsuitable or suitable for all present equipment.

### 4. Calculations and report integration
Only implement selected rules after licensed source review and independent test vectors. Select an A4 reporting product or resolve IET form permissions. Keep completeness separate from electrical acceptance. Generated output is “draft” until reviewed/signed by the responsible competent person.

## Required verification before claiming useful safety-related automation

- Units, missing versus zero values, decimal handling and out-of-range entries.
- Separate L–N PSC and L–E PEFC, test location and correct protective-device location.
- Ring/radial topology, lead offsets/drift, unequal conductor sizes, parallel paths and excluded equipment.
- Temperature correction and use of tabulated versus measured limits with source evidence.
- RCD type/test waveform/mode; no indiscriminate application of old 5× test rules to every case.
- AC/PV/storage/backup modes and bidirectional suitability where applicable.
- Manufacturer time-current/let-through/backup data, not nominal breaker curve alone.
- C1/C2/FI versus C3 overall-report logic, without automatic observation coding.
- Reproducible exports, evidence immutability, audit trail, privacy controls and backups.
- Independent competent electrical review against licensed A4/GN3 sources and representative case reports.

No implementation should claim whole-house BS 7671 compliance merely because these software tests pass.
