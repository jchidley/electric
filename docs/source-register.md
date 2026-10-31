# Electrical sources and verification register

Checked **31 October 2026** using live HTTPS retrieval of the official pages linked below. HTML page text was inspected; linked PDFs and licensed standards were **not** inspected in this check. HTTP success alone is not technical verification. This is a partial register, not a claim that every standard in the [scope map](standards-scope.md) has been verified.

## Sources inspected

| Source | Designation / edition information actually observed | What this establishes / remaining limits |
|---|---|---|
| [IET edition checker](https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/ensure-you-are-up-to-date-with-bs-7671/) | **BS 7671:2018+A4:2026**, current; A2 transition ended **15 October 2026**. Page lists GN3 tenth-edition first-printing errata (May 2026), among other corrections. | Confirms publication baseline already recorded in `standards-and-tools.md`. Not verification of clauses, full amendment content or downloaded errata. Page also retains older transition wording in its historical download section; distinguish that from its current-edition statement. |
| [England: Approved Document P](https://www.gov.uk/government/publications/electrical-safety-approved-document-p) | “Electrical safety: Approved Document P”; publication page dated 1 January 2013; explicitly England. | Identifies statutory guidance for electrical safety in dwellings and states it explains notification. PDF and actual notification rules not checked here. |
| [Wales: Approved Document P](https://www.gov.wales/building-regulations-guidance-part-p-electrical-safety) | “Approved Document P: electrical safety (dwellings)”; page published/updated 3 April 2017; says to also refer to September 2013 amendment slip. | Establishes separate Welsh guidance and amendment dependency. Does not verify detailed Welsh notification rules. |
| [Scotland: Building regulations](https://www.gov.scot/policies/building-standards/monitoring-improving-building-regulations/) | Building (Scotland) Regulations 2004; page identifies technical handbooks for use from **6 April 2026**, including domestic handbook. | Confirms jurisdiction-specific route and date-sensitive handbook selection. Handbook clauses and warrant applicability not checked. |
| [Northern Ireland: Technical Booklets](https://www.finance-ni.gov.uk/articles/building-regulations-technical-booklets) | Lists current booklets and amendments, including AMD 9, May 2025. **Technical Booklet P concerns sanitary appliances**, not England/Wales electrical Part P. | Confirms separate guidance system. Page explains that guidance is not the only compliance route and following it does not guarantee compliance in every circumstance. No project-specific legal assessment made. |
| [HSE GS38](https://www.hse.gov.uk/pubns/books/gs38.htm) | “Electrical test equipment for use on low voltage electrical systems”, **GS38, fourth edition, 2015**. | Page supports dead working/testing wherever possible and explains limited circumstances for live work under the Electricity at Work Regulations 1989. Full PDF not inspected; do not derive detailed probe specifications from this check. |
| [Electrical Safety First Best Practice Guides](https://www.electricalsafetyfirst.org.uk/professional-resources/best-practice-guides/) | Index identifies BPG2 safe isolation, BPG4 EICR, BPG5 fire performance, BPG7 instrument accuracy, BPG8 plug-in testers, BPG10 rental and BPG11 communal areas. | Confirms topics and availability on the index, not individual guide editions or detailed requirements. Index says BPG3 microgeneration is being rewritten and unavailable. It also warns that plug-in testers alone cannot establish socket safety. |

## Unresolved publisher verification

[BSI Knowledge search](https://knowledge.bsigroup.com/search?query=BS%207430) returned HTTP 200 but only a JavaScript application shell, with no usable standard metadata. No BSI standard edition or technical requirement was verified through it. A browser-capable catalogue check or licensed access is needed before relying on these references.

| Candidate references in the scope map | Exact title / edition / amendments / transition status |
|---|---|
| BS 7430; BS 951 | Not verified in this check |
| BS 6004; BS 7211; BS 5467; BS 6724; BS EN 50525 series | Not verified in this check; identify actual cable and applicable part |
| BS 1363 series; BS 1362; BS EN 60670 series; BS EN 60669 series | Not verified in this check; identify applicable product/part |
| BS EN 60898-1; BS EN 61008-1; BS EN 61009-1; BS EN 61439-3; BS EN 62423 | Not verified in this check; current designation may include IEC |
| BS EN 62606; BS EN / BS EN IEC 61643 series; BS EN 60529 | Not verified in this check; select applicable part |
| BS EN 61557 series; BS EN 61243-3 | Not verified in this check; select applicable part |
| BS 5839-6; BS 5839-1; BS EN 14604; BS EN 54 series; BS EN 50291-1; BS EN 50292 | Not verified in this check |
| BS 5266-1; BS EN 1838; BS EN 50172; BS EN / BS EN IEC 62305 series | Not verified in this check |
| BS EN IEC 61851 / 62196 series; BS EN IEC 62446-1; BS EN IEC 62548 series; PAS 63100 | Not verified in this check, including exact current prefix and part structure |

These rows deliberately retain candidate identifiers rather than fabricate exact titles or editions. The scope-map descriptions are orientation only. Do not promote any row to “verified” without inspecting publisher metadata and recording the exact designation/title, status, source URL, check date and access depth. Verifying a catalogue entry still does not establish a technical clause.

## Maintaining this register

- Record normative standards, guidance, legislation and manufacturer instructions as different source types.
- For a calculation rule, record the applicable edition, clause/table, conditions and exceptions from accessible authoritative text; metadata-only verification is insufficient.
- Check legislation in the relevant nation and at the relevant date. The government landing-page checks above are not a comprehensive review of electrical, rental, fire or building law.
- Keep restricted source text out of Git. Link to publisher landing pages and preserve only permitted evidence.
- Preserve disagreements as unresolved until examined. This check did not resolve the historical FI/form conflict recorded in `standards-and-tools.md`.
