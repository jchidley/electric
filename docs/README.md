# House electrical evidence and testing plan

Assessment date: **27 October 2026**. This is an evidence baseline and implementation proposal, **not an EICR, certificate, installation design approval or declaration of compliance**.

- **[Working local evidence app](evidence-app.md):** dated SQLite records, browser entry, gaps, tasks and frozen worksheets.
- [Evidence inventory](evidence-inventory.md): what was consolidated and its provenance.
- [What we can say today](current-assessment.md): observations, limitations and missing evidence.
- [Standards and available tools](standards-and-tools.md): current A4 sources and build/buy options.
- [UK domestic standards scope](standards-scope.md): related installation/product standards, conditional systems and nation-specific legal boundaries.
- [Source verification register](source-register.md): live official-source checks, access limits and unresolved standard editions.
- [Domestic work checklist](domestic-work-checklist.md): applicability, building interfaces, stop conditions and software rule acceptance.
- [Whole-house testing system proposal](testing-system-plan.md): smallest useful system and validation gates.
- [A4 IET-based draft forms](form-drafts.md): populated private EIC/EICR drafts, editable shared evidence and regeneration.

## Local originals and privacy

Household originals, personal details, session archives and third-party reference snapshots are in **`private/`**, deliberately ignored by Git. They exist locally in this repository but will **not** be included in a clone or push. Do not remove that exclusion or publish these records without a separate privacy/licensing review. Git is not currently a backup of the originals.

`private/checksums.json` hashes the original document snapshots. Workbook cells, cached values and formula metadata are extracted to `private/extracted/`. Extracts are evidence, not recalculated or independently verified measurements.

Re-extract staged workbooks:

```bash
uv run --no-project python scripts/consolidate_evidence.py
uv run --no-project --with pymupdf==2.0 python -m unittest discover -s tests
```

Do not run the old calculator binaries to regenerate evidence: they overwrite Markdown files. Their arithmetic and standards assumptions have not been approved.
