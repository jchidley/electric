# Current standards and available tools

Checked **27 October 2026**, by reading the linked publisher/vendor pages. Availability and marketing claims can change. No paid standard was acquired, no product installed/trialled and no purchase made.

A subsequent bounded live check is recorded in the [31 October source register](source-register.md). It reconfirms the IET edition baseline but does not verify every related standard or resolve the FI/form conflict below. Use the [scope map](standards-scope.md) and [domestic work checklist](domestic-work-checklist.md) for broader applicability.

## Standards baseline

The [IET current-edition page](https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/ensure-you-are-up-to-date-with-bs-7671/) identifies **BS 7671:2018+A4:2026** as current and says the A2 transition ended **15 October 2026**. “2018” remains the base edition year; A4 is the 2026 amendment, not a separate “A4 2018” standard.

The [IET A4 publications page](https://electrical.theiet.org/guidance-and-codes-of-practice/publications-by-category/amendment-42026-to-bs-76712018-iet-wiring-regulations/) lists:
- BS 7671:2018+A4:2026, Orange Book.
- On-Site Guide, **9th edition**.
- Guidance Note 3: Inspection & Testing, **10th edition**.
- Check the current-edition page for applicable errata; it lists GN3 tenth-edition first-printing errata (May 2026).

The current-edition page highlights stationary secondary batteries, functional earthing/ICT, PoE and medical locations among A4 changes. Those highlights are **not a complete A4 change analysis**. Battery provisions are potentially relevant to the garden's storage plans; medical-location schedules are not automatically applicable to a domestic bathroom.

A licensed copy of the standard, current GN3/OSG and applicable errata are needed before implementing normative test limits, exemptions or design rules. Website summaries cannot supply a reliable complete rule engine. BS 7671 is a technical standard; Building Regulations/Part P and other applicable legal obligations are separate.

## Installation certification versus periodic reporting

- **EIC:** certification of new installation work/additions/alterations as appropriate, including design, construction and initial verification responsibilities.
- **Minor Works certificate:** only for qualifying minor work; not a substitute for an EIC where a new circuit is provided.
- **EICR:** condition of an existing installation for continued service, with agreed scope, limitations, observations and supporting schedules. It does not retrospectively certify original construction.

Existing installations are assessed against current safety requirements with regard to their history and condition. An older installation need not meet every detail of the latest edition to remain safe.

[Electrical Safety First Best Practice Guide 4, issue 7.4](https://www.electricalsafetyfirst.org.uk/professional-resources/best-practice-guides/) explicitly addresses BS 7671:2018+A4:2026 and domestic EICR classification. It was downloaded and its text inspected:
- **C1:** danger present; immediate action required.
- **C2:** potentially dangerous; urgent remedial action required.
- **C3:** improvement recommended.
- **FI:** further investigation required without delay.
- BPG4 treats C1, C2 or FI as affecting a satisfactory assessment; C3 alone does not. **Source conflict discovered during form preparation:** the downloaded IET A4 EICR instead describes FI as advisory/not affecting assessment. This remains unresolved; see [form drafts](form-drafts.md). No report assessment rule has been implemented and no report may be issued from these drafts.
- Codes depend on actual evidence/context and competent judgement, not a simplistic “different from today's design rule = fail” algorithm.

FI is a report classification, not a generic placeholder for every uncollected field in this repository.

## Forms and software

| Option | Verified availability / claim | Fit and limitation |
|---|---|---|
| [IET model forms](https://electrical.theiet.org/bs-7671-18th-edition-wiring-regulations/model-forms/) | Free A4 EIC, EICR, Minor Works PDFs; EICR PDF includes circuit details, test results and inspection schedule | Best reference for report structure. Does not automate judgement or perform tests |
| [ElectricalOM](https://electricalom.com/site/) | Vendor links update 2026.10 explicitly labelled BS 7671:2018+A4:2026; design/cable sizing and UK Forms add-on advertised | Strong candidate for circuit/network design plus reporting. Exact licence tier, forms coverage, import/export and instrument integration need trial confirmation |
| [Castline CableCalc / FormFill](https://www.castlinesystems.co.uk/) | Vendor advertises CableCalc 18-4 and FormFill A4:2026 support | Separate design and certification functions; compatible-instrument support advertised, **KT64DL compatibility not verified** |
| [Tysoft EasyCert](https://www.tysoft.co.uk/) | Vendor news dated 5 October 2026 announces A4 support; EIC/periodic/minor-work certificate software and mobile workflow advertised | Candidate for field collection/reporting; exact edition, export and instrument capabilities need trial confirmation |
| This repository | Historical Rust experiments and consolidated evidence | Not A4 validated and not a certification product. Suitable starting point for an evidence/record layer, not immediate replacement of established design/reporting software |

These are **publisher/vendor claims**, not independent certification of products, their calculations or their suitability for this house. No price or free-tier entitlement was verified. No maintained open-source A4 whole-house certification engine was established by this bounded research; this is not a claim that none exists.

### IET form licensing matters

The forms page permits copying/manipulation subject to specific conditions, including use solely in connection with an electrical contracting business, no resale of blank forms and no reproduction of the IET logo. It disclaims IET checking or endorsement and includes a time limit.

**Do not assume those terms authorise redistributing a form-based open-source application or private DIY use.** Clarify permission for the intended use before incorporating form artwork/text. A self-authored evidence schema is distinct from copying their forms; mapping/export still needs review. Full standards tables/text must not be copied into the repository without rights.

## Recommendation

For an EICR needed now: a competent inspection using current A4 forms/reporting software and appropriate instruments. Build this repo's evidence inventory, durable circuit IDs and raw-result capture first; trial a current reporting product before recreating its forms. Use design software for actual alterations rather than expanding the prototype's hard-coded formulas prematurely.
