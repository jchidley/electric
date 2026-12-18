# Domestic electrical applicability and acceptance checklist

Use with the [standards map](standards-scope.md) and [source register](source-register.md). This is a scoping aid, not an inspection schedule or permission to perform work. Ask only for information that materially affects the answer; a general explanation need not become a full design questionnaire.

## Establish applicability

- **Purpose:** explanation, proposed design, alteration, fault diagnosis, initial verification or periodic condition assessment?
- **Location/use:** UK nation, dwelling type, owner-occupied/rented/HMO, communal areas or workplace elements; relevant work/assessment date.
- **Existing evidence:** installed versus proposed equipment, circuit identity and topology, prior certificates, changes and present observations. Separate current readings from historical/reported data.
- **Supply:** confirmed earthing arrangement, service characteristics, origin and downstream boards, protective devices and any alternative source. Establish supply/earthing arrangement and protective-device characteristics before applying disconnection, bonding, RCD or fault-current rules; do not infer TN-S/TN-C-S from appearances or old records alone, and do not conflate R1+R2, ring end-to-end values, Ze, Zs, L–N PSC and PEFC.
- **Circuit design:** load and distribution, actual cable construction/CPC, route, installation method, insulation/grouping/temperature, length, voltage drop, overload/fault protection, disconnection and protective-device data. Distinguish protective-device rating, design current, installed cable current-carrying capacity and actual current; never infer a safe rating from conductor size alone.
- **Ring finals:** do not assume equal sharing or describe each leg as half the circuit rating. Identify whether the ring is intact, a spur or a broken ring; never endorse retaining ring protection on an unassessed remaining radial. Verify applicable ring-specific requirements from the relevant BS 7671 edition.
- **Domestic locations:** bathrooms/shower rooms, concealed cable routes, outdoor accessories, buried cables and detached garages/outbuildings. Check relevant special-location requirements rather than assuming one generic domestic rule.
- **Special loads/sources:** cooking, showers, electric heating/heat pumps, EV charging, PV, storage and backup. Check RCD suitability, isolation, source interaction, neutral/earthing arrangements, changeover and DNO requirements where relevant.
- **Building interfaces:** penetrations and fire stopping, structural drilling/notching, damp/weather exposure, ventilation and suspected asbestos before disturbing building fabric. Seek appropriate specialist input; electrical calculations do not approve structural or asbestos work.
- **Equipment:** exact manufacturer/model, installation instructions, environmental suitability and declared assembly compatibility. Matching physical fit or individual product standards does not establish consumer-unit compatibility.
- **Verification/reporting:** applicable inspection and tests, safe method, suitable instruments and their accuracy checks, limitations, competent reviewer and correct report type. A plug-in socket tester is not a complete verification method.

## Stop and escalate

For exposed live parts, burning/overheating, damaged service equipment, suspected lost neutral/PEN or uncertain isolation, stop ordinary troubleshooting advice. Prioritise avoiding contact/use and safe isolation only where safe without exposure; seek urgent competent assistance or the network operator as appropriate. For fire or immediate threat to life, use emergency services. Do not suggest live work, bypassing protection, removing service fuses, opening sealed DNO equipment, repeated energisation or energising an unverified alteration to obtain evidence.

Prioritise safe isolation, proving dead with suitable equipment and competent inspection/testing. Live verification may be needed in a competent person's planned test sequence; that is not permission for unqualified live probing. Prefer dead tests where suitable. Include PV, batteries, generators and other backfeeds in any isolation assessment.

## Software rule acceptance

Before relying on a new or changed electrical calculation or automated judgement:

1. Record the requirement and verified normative source: edition, clause/table and access limits. Record manufacturer inputs where relied on.
2. State supported topology, supply/earthing assumptions, input meanings/units, conditions, exclusions and exceptions. Unsupported or missing safety-critical inputs must yield **not assessed / unsupported**, not a pass or guessed fallback.
3. Keep measured, reported and derived quantities distinct. Show the calculation path and rounding; do not round an unsafe result into a pass.
4. Test independent reference examples, exact limits and values immediately either side, unit conversions, invalid inputs and relevant topology differences. Use physical invariants or cross-checks where useful.
5. Verify that ring and radial logic are not conflated; that current capacity, device rating and current flow remain distinct; and that fault-current and resistance quantities use the correct paths.
6. Check failed/unknown inputs cannot produce compliance claims. Automated tests demonstrate implementation behaviour, not site safety or professional certification.
7. Run the applicable project tests and document remaining limitations. Obtain competent independent review before real-world design/certification reliance.

For existing installations, distinguish **new-work requirements**, **improvement recommendations** and **evidence of danger**. No automatic EICR code follows simply from age, a missing field or a difference from today's design standard.
