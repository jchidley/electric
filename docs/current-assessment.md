# What we can say today

**27 October 2026 — insufficient evidence to assess the house as satisfactory or unsatisfactory. No EICR has been performed here.** Missing evidence is not automatically a defect or an EICR FI code.

## Evidence-supported findings

### Historical house measurements

The workbook labels its resistance column “R1 + R2”. It subtracts a baseline/null reading:

| Sheet date | Area | Baseline | Adjusted recorded values / notes |
|---|---|---:|---|
| 2022-01-01 | Garage | 0.65 Ω | Examples 0.06–0.48 Ω; readings near the inner-room end are larger |
| 2022-04-15 | Upstairs sockets | 0.68 Ω | Up to 0.71 Ω; three locations marked “Spur?”, one “Dud” |
| 2022-04-16 | Downstairs sockets | 0.69 Ω | Up to 0.51 Ω; “Spur”, “Disconnect” and “Not tested” notes |

These are historical notes, not present-condition findings. Test setup, lead nulling stability, circuit topology, conductor sizes and complete end-to-end ring tests are not established by these extracts. Do not re-label these values as measured Zs or L–N supply impedance.

The voltage-drop formula divides adjusted resistance by 2⅔ before multiplying by load, but “Power loss” uses the unconverted adjusted resistance times current squared. Example: Down Sockets row 5 gives 3 V at 32 A but 256 W, rather than 96 W from V-drop × I. These columns are not mutually consistent for the same supply path. The “mOhm/m” column actually divides resistance by a per-metre constant and appears to estimate length. Neither the inferred length nor the voltage-drop conversion is accepted without reconstructing ring-test assumptions.

### Instrument history

Repair letter: Kewtech **KT64DL**, serial **8246082**, resistance drift requiring repeated nulling. No repair completion or calibration certificate found.

Tester workbook: archived shorted-lead readings approximately 0.85–0.94 Ω; newer readings approximately 0.59–0.63 Ω. Corrected reference checks are much closer to their nominal resistances. This supports an additive-offset explanation for some error, not proof of stability during house tests or present instrument fitness.

The resistance reference checks are **not house L–N PSC measurements**. Their insulation reference checks are **not house insulation-resistance results**.

### Reported installation details (not independently verified)

Single-phase UK domestic supply; external Ze reportedly 0.2 Ω at supplier terminals; 25 mm² tails approximately 2–3 m; largest existing breaker reportedly B32; hob discussed assuming 6 mm² and 5–6 m to its switch. Originally apparently TN-S, with network repair history; present DNO earthing classification unconfirmed.

230 / 0.2 = 1.15 kA is an **estimate of PEFC at that point**, not measured L–N PSC. The Kewtech's actual L–N result is missing. The earlier 16 kA figure was illustrative, not an established maximum applicable to this particular service. Breaking capacity must be assessed at the protective device, with manufacturer-declared backup coordination where relied on, not using fault current only at a distant socket.

Garage route/size is unresolved: garden 50 m / 25 mm² five-core proposal; code 45 m default; later conversation approximately 40 m / possible 16 mm². None establishes what is installed.

## Whole-house evidence gaps

| Area | Evidence needed before assessment |
|---|---|
| Scope and history | Purpose, occupancy/use, previous EIC/EICR, alterations, agreed extent/limitations and access |
| Supply and earthing | DNO arrangement, supply characteristics/service protection, origin Ze/PSC/PEFC with method/date, earthing and main bonding |
| Board/circuit inventory | Every board and circuit, circuit purpose/topology, conductor/CPC details, installation method, protective-device exact make/model/rating/type/breaking capacity |
| Visual inspection | Enclosures, barriers, terminations, thermal damage, earthing/bonding, identification, concealed/outdoor routes and mechanical protection, relevant special locations |
| Dead-test evidence | Applicable protective-conductor continuity, ring continuity/cross-connections, insulation resistance with test voltage/configuration and excluded equipment, polarity |
| Live/functional evidence | Applicable Zs/disconnection verification, RCD type/rating/test mode/results, functional checks, SPD/AFDD checks where applicable |
| Other supplies | Whether PV, storage, EV charging or backup actually exists; isolation, bidirectional equipment suitability, source-changeover/neutral-earthing arrangements and applicable verification |
| Instrument assurance | Repair outcome, present verification/calibration/accuracy evidence, leads/null records, capability for installed RCD types and relevant test methods |
| Engineering evidence | Cable/device data, voltage drop, overload and short-circuit withstand, fault energy and manufacturer backup/selectivity claims where relied on |
| Reporting | Observations linked to evidence, competent classification, remedial actions, reviewer/inspector details, signatures and retest recommendation |

Testing must be planned and carried out by a competent person using safe isolation and suitable instruments; do not conduct live tests or disturb DNO equipment to fill an application field. A limitation must be explicit, not silently converted to “pass”.

## What cannot be concluded

- No present compliance, safety, ring integrity or satisfactory-EICR conclusion.
- No automatic C1/C2/C3/FI classification from an old “Dud”, “Spur?” or resistance value.
- No blanket requirement to rewire or upgrade every older feature merely because A4 is current.
- No conclusion that proposed solar/battery/garage equipment has been installed.
- No resolution of the historical method-101 table ambiguity from an authoritative IET source.
