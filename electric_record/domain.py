"""Domain vocabulary and validation shared by entry, snapshots and worksheets."""

from datetime import date
from decimal import Decimal, InvalidOperation

from .iet_fields import ATOMIC_FIELDS

# key, label, applicable subjects, unit, form families, suggested follow-up
FIELDS = [
    (
        "address",
        "Installation address",
        "installation",
        "",
        "eic eicr minor",
        "Confirm installation identity.",
    ),
    (
        "supply",
        "Supply conductors / nominal characteristics",
        "installation",
        "",
        "eic eicr minor",
        "Record supply information and its source.",
    ),
    (
        "earthing",
        "Earthing arrangement",
        "installation",
        "",
        "eic eicr minor",
        "Obtain/confirm the applicable supply earthing arrangement.",
    ),
    (
        "ze",
        "External earth-loop impedance Ze",
        "installation",
        "ohm",
        "eic eicr minor",
        "Find the original result or plan appropriate verification.",
    ),
    (
        "psc",
        "Origin L-N PSC",
        "installation",
        "kA",
        "eic eicr minor",
        "Find an applicable PSC result with location and method.",
    ),
    (
        "pefc",
        "Origin L-E PEFC",
        "installation",
        "kA",
        "eic eicr minor",
        "Find an applicable PEFC result; do not substitute L-N PSC.",
    ),
    (
        "maximum_demand",
        "Maximum demand",
        "installation",
        "A",
        "eic eicr",
        "Document the load assessment and assumptions.",
    ),
    (
        "bonding",
        "Earthing and protective bonding details",
        "installation",
        "",
        "eic eicr minor",
        "Record sizes, connections and verification evidence.",
    ),
    (
        "alternative_sources",
        "Other sources / operating modes",
        "installation",
        "",
        "eic eicr minor",
        "Confirm presence/absence of PV, storage and backup.",
    ),
    (
        "device",
        "Protective device identity / standard / rating",
        "board circuit",
        "",
        "eic eicr minor",
        "Inspect/photograph the exact device markings.",
    ),
    (
        "cable",
        "Cable / live and CPC sizes",
        "circuit",
        "",
        "eic eicr minor",
        "Establish conductor details, rather than infer them from a breaker.",
    ),
    (
        "method",
        "Wiring / installation method",
        "circuit",
        "",
        "eic eicr minor",
        "Inspect or obtain installation-route evidence.",
    ),
    (
        "topology",
        "Circuit topology",
        "circuit",
        "",
        "eic eicr minor",
        "Establish circuit layout and point mapping.",
    ),
    (
        "point_count",
        "Number of points served",
        "circuit",
        "count",
        "eic eicr",
        "Map all points; sampled readings do not establish the count.",
    ),
    (
        "breaking_capacity",
        "Breaking capacity",
        "board circuit",
        "kA",
        "eic eicr",
        "Obtain exact device/manufacturer information.",
    ),
    (
        "max_zs",
        "Permitted Zs with source",
        "circuit",
        "ohm",
        "eic eicr minor",
        "Establish the applicable device limit and its source.",
    ),
    (
        "r1",
        "Ring end-to-end line r1",
        "circuit",
        "ohm",
        "eic eicr minor",
        "Establish applicability and appropriate continuity-test evidence.",
    ),
    (
        "rn",
        "Ring end-to-end neutral rn",
        "circuit",
        "ohm",
        "eic eicr minor",
        "Establish applicability and appropriate continuity-test evidence.",
    ),
    (
        "r2",
        "Ring end-to-end CPC r2",
        "circuit",
        "ohm",
        "eic eicr minor",
        "Establish applicability and appropriate continuity-test evidence.",
    ),
    (
        "r1r2",
        "R1 + R2",
        "circuit point",
        "ohm",
        "eic eicr minor",
        "Record method and coverage; do not infer ring integrity from one result.",
    ),
    (
        "cpc_r2",
        "Protective conductor R2",
        "circuit point",
        "ohm",
        "eic eicr minor",
        "Record applicable continuity method and coverage.",
    ),
    (
        "ir_voltage",
        "Insulation test voltage",
        "circuit point",
        "V",
        "eic eicr minor",
        "Record the test voltage and configuration/excluded equipment.",
    ),
    (
        "ir_ll",
        "Insulation resistance live-live",
        "circuit point",
        "Mohm",
        "eic eicr minor",
        "Plan applicable testing considering connected equipment.",
    ),
    (
        "ir_le",
        "Insulation resistance live-earth",
        "circuit point",
        "Mohm",
        "eic eicr minor",
        "Plan applicable testing considering connected equipment.",
    ),
    (
        "polarity",
        "Polarity evidence",
        "circuit point",
        "",
        "eic eicr minor",
        "Record verification method and tested locations.",
    ),
    (
        "zs",
        "Measured earth-loop impedance Zs",
        "circuit point",
        "ohm",
        "eic eicr minor",
        "Obtain applicable results with test location and conditions.",
    ),
    (
        "rcd",
        "RCD identity / type / rating / I-delta-n",
        "board circuit",
        "",
        "eic eicr minor",
        "Record exact RCD details and applicability.",
    ),
    (
        "rcd_time",
        "RCD operating time",
        "circuit point",
        "ms",
        "eic eicr minor",
        "Record test waveform/current/mode with the result.",
    ),
    (
        "functional",
        "Functional / RCD button / SPD / AFDD checks",
        "board circuit",
        "",
        "eic eicr minor",
        "Inspect applicable equipment; distinguish individual checks.",
    ),
    (
        "inspection",
        "Visual inspection evidence",
        "installation board circuit point",
        "",
        "eic eicr minor",
        "Record item, coverage and limitations; not a blanket pass.",
    ),
    (
        "scope",
        "Work or inspection scope and limitations",
        "installation",
        "",
        "eic eicr minor",
        "Define the particular work/inspection; not assumed whole-house scope.",
    ),
    (
        "work",
        "Design / construction / work description",
        "installation circuit",
        "",
        "eic minor",
        "Identify actual work and responsible persons; do not infer retrospective certification.",
    ),
    (
        "instrument_assurance",
        "Instrument verification / repair / capability",
        "instrument",
        "",
        "eic eicr minor",
        "Obtain verification/repair evidence and establish applicable capability.",
    ),
    (
        "configuration_change",
        "Configuration change",
        "installation board circuit point",
        "",
        "eic eicr minor",
        "Review relevance of evidence predating this change.",
    ),
    (
        "raw_resistance",
        "Historical raw resistance",
        "point",
        "ohm",
        "eic eicr minor",
        "Reconstruct the original test setup before interpreting.",
    ),
    (
        "lead_null",
        "Historical lead/null baseline",
        "point",
        "ohm",
        "eic eicr minor",
        "Establish lead correction and stability.",
    ),
    (
        "corrected_resistance",
        "Calculated raw minus baseline",
        "point",
        "ohm",
        "eic eicr minor",
        "Calculation only; does not establish current R1+R2 or Zs.",
    ),
    (
        "historical_note",
        "Historical source note",
        "point",
        "",
        "eic eicr minor",
        "Review against the present location; do not automatically assign an EICR code.",
    ),
]
FIELDS.extend(
    (
        key,
        label,
        subjects,
        unit,
        forms,
        "Record this exact IET field with source, date and qualifications.",
    )
    for key, label, subjects, unit, forms in ATOMIC_FIELDS
)
REGISTRY = {
    key: {
        "key": key,
        "label": label,
        "subjects": subjects.split(),
        "unit": unit,
        "forms": forms.split(),
        "follow_up": follow,
    }
    for key, label, subjects, unit, forms, follow in FIELDS
}
KINDS = ("measurement", "observation", "reported", "transcription", "calculation")
STATES = ("recorded", "not_tested", "not_recorded", "inaccessible", "not_applicable")
SUBJECTS = ("installation", "board", "circuit", "point", "instrument")
BANNER = "PARTIAL EVIDENCE WORKSHEET — NOT AN EIC, EICR OR ISSUED CERTIFICATE"


def day(value):
    if not value:
        return None
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError("Dates must be YYYY-MM-DD.")
    return value


def validate_evidence(data, subject_kind):
    field = REGISTRY.get(data.get("field"))
    if not field or subject_kind not in field["subjects"]:
        raise ValueError("That field does not apply to this subject type.")
    if data.get("kind") not in KINDS or data.get("state") not in STATES:
        raise ValueError("Choose a recognised evidence kind and state.")
    value = "" if data.get("value") is None else str(data["value"]).strip()
    reason = str(data.get("qualification") or "").strip()
    state = data["state"]
    if state == "recorded" and not value:
        raise ValueError(
            "A recorded result needs a value; use an explicit missing state instead."
        )
    if state != "recorded" and value:
        raise ValueError("Missing/not-applicable states must not contain a result.")
    if state != "recorded" and not reason:
        raise ValueError("Explain why this result is unavailable or not applicable.")
    if not str(data.get("source") or "").strip():
        raise ValueError("Record a source or operator reference.")
    if field["unit"] and state == "recorded":
        try:
            number = Decimal(value)
        except InvalidOperation:
            raise ValueError(
                "Use a finite non-negative decimal; put range/limit notation in the qualification."
            )
        if not number.is_finite() or number < 0:
            raise ValueError("Use a finite non-negative decimal.")
        if field["unit"] == "count" and number != number.to_integral_value():
            raise ValueError("A point count must be a whole number.")
    observed = day(data.get("observed_on"))
    if data["kind"] == "measurement" and not observed:
        raise ValueError(
            "A directly entered measurement requires its observation date; use transcription for an undated historical source."
        )
    if data["kind"] == "measurement" and not str(data.get("method") or "").strip():
        raise ValueError(
            "A directly entered measurement requires a method and test conditions."
        )
    if data["kind"] == "calculation" and not str(data.get("method") or "").strip():
        raise ValueError("A calculation requires its formula, inputs and assumptions.")
    return {
        **data,
        "value": value or None,
        "qualification": reason,
        "observed_on": observed,
        "unit": field["unit"],
    }
