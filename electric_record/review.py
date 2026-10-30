"""Human-oriented review of existing information; no worksheet field expansion."""

from collections import defaultdict

from .domain import REGISTRY
from .views import esc, token_input


def active(record, subject_id=None):
    query = """SELECT e.* FROM evidence e
        WHERE NOT EXISTS (SELECT 1 FROM evidence newer WHERE newer.supersedes_id=e.id)"""
    args = ()
    if subject_id is not None:
        query += " AND e.subject_id=?"
        args = (subject_id,)
    return [dict(row) for row in record.db.execute(query + " ORDER BY e.id", args)]


def source_label(row):
    # Explain the known import chain without pretending the intermediary is original.
    if row["field"] == "address" and "repair letter" in row["qualification"].lower():
        return "Repair letter (via imported house record)"
    return (
        "Imported context (original source not linked)"
        if row["source"] == "house-record.json"
        else row["source"]
    )


def value(row):
    return (
        (str(row["value"]) + " " + row["unit"]).strip()
        if row["state"] == "recorded"
        else row["state"].replace("_", " ")
    )


def save_edits(record, subject_id, params):
    """All edits succeed together; stale submissions cannot replace newer history."""
    subject_id = int(subject_id)
    record.subject(subject_id)
    submitted = {int(k[6:]): v for k, v in params.items() if k.startswith("value_")}
    if not submitted:
        raise ValueError("No values were submitted.")
    record.db.execute("BEGIN IMMEDIATE")
    try:
        rows = {r["id"]: r for r in active(record, subject_id)}
        if not submitted.keys() <= rows.keys():
            raise ValueError(
                "This record changed while you were editing. Reload it before saving."
            )
        changed = []
        for ident, new_value in submitted.items():
            row = rows[ident]
            if row["state"] != "recorded":
                raise ValueError(
                    "Use the detailed editor to change an unavailable result."
                )
            if new_value.strip() == row["value"]:
                continue
            note = (
                params.get("reason", "").strip()
                or "Corrected by the user in the installation record."
            )
            data = dict(
                row,
                value=new_value,
                supersedes_id=ident,
                source_key=None,
                qualification=note
                + (
                    " Previous qualification: " + row["qualification"]
                    if row["qualification"]
                    else ""
                ),
            )
            changed.append(record.add_evidence(data, commit=False))
        record.db.commit()
        return changed
    except Exception:
        record.db.rollback()
        raise


def home(record):
    subjects = record.subjects()
    rows = active(record)
    by_subject = defaultdict(list)
    for row in rows:
        by_subject[row["subject_id"]].append(row)
    content = """<p class="muted">Review what is already known. Edit details in place; earlier versions are kept automatically.</p>
<div class="viewer-actions"><a class="button" href="/history">Review historical tests</a>
<a href="/worksheets">Prepare an IET worksheet</a></div>"""
    for kind, heading in [
        ("installation", "Property & supply"),
        ("board", "Distribution boards"),
        ("instrument", "Instruments"),
    ]:
        content += f'<section class="panel"><h2>{heading}</h2>'
        selected = [s for s in subjects if s["kind"] == kind]
        if not selected and kind == "board":
            content += '<p>No boards identified yet. Identify the actual board before assigning historical circuit groups.</p><a href="/subjects">Register a board</a>'
        for subject in selected:
            sid = subject["id"]
            content += f"<h3>{esc(subject['label']) if kind != 'installation' else 'Property'}</h3>"
            fields = defaultdict(list)
            for row in by_subject[sid]:
                fields[row["field"]].append(row)
            for key, candidates in fields.items():
                content += f'<div class="review-row"><div><strong>{esc(REGISTRY[key]["label"])}</strong>'
                for row in candidates:
                    content += f"<p>{esc(value(row))}</p>"
                if len(candidates) > 1:
                    content += '<p class="missing">Different recorded values — review the sources; none is selected automatically.</p>'
                if key == "address":
                    content += '<p class="muted">Check that this is the property these documents describe. Saving an edit does not verify other records.</p>'
                content += (
                    f'</div><a href="/review/edit?subject_id={sid}">Edit</a></div>'
                )
            content += f'<a href="/review/edit?subject_id={sid}">Review details &amp; sources →</a>'
        content += "</section>"
    content += '<section class="panel"><h2>Circuits &amp; historical groups</h2><p class="muted">Historical groups are not verified circuit identities. Open a row to edit recorded details or review its readings.</p><div class="table-scroll"><table><tr><th>Circuit / group</th><th>Board</th><th>Recorded details</th><th></th></tr>'
    lookup = {s["id"]: s for s in subjects}
    for subject in subjects:
        if subject["kind"] != "circuit":
            continue
        parent = lookup.get(subject["parent_id"], {})
        details = "; ".join(
            REGISTRY[r["field"]]["label"] + ": " + value(r)
            for r in by_subject[subject["id"]]
        )
        content += f'<tr><td>{esc(subject["label"])}</td><td>{esc(parent.get("label")) if parent.get("kind") == "board" else "Not identified"}</td><td>{esc(details) or "No circuit details recorded"}</td><td><a href="/review/edit?subject_id={subject["id"]}">Edit details</a><br><a href="/history?circuit_id={subject["id"]}">Readings</a></td></tr>'
    return (
        content
        + '</table></div><p><a href="/subjects">Register a circuit</a></p></section>'
    )


def editor(record, sid, token, message=""):
    subject = record.subject(sid)
    rows = sorted(
        active(record, sid),
        key=lambda row: (list(REGISTRY).index(row["field"]), row["id"]),
    )
    counts = defaultdict(int)
    for row in rows:
        counts[row["field"]] += 1
    content = f'<p><a href="/">← Installation record</a> · <a href="/history">Historical tests</a></p><section class="panel"><h2>{esc(subject["label"])}</h2>'
    if message:
        content += f'<p class="banner" role="status">{esc(message)}</p>'
    content += """<p>Edit recorded information below. Save keeps the original entry and its source history.
For a fresh test, use <strong>Record a new observation / test</strong> instead.</p>"""
    if rows:
        content += f'<form method="post" action="/review/save">{token_input(token)}<input type="hidden" name="subject_id" value="{sid}">'
        for row in rows:
            label = REGISTRY[row["field"]]["label"]
            content += f'<section class="edit-field"><label>{esc(label)}'
            if row["unit"]:
                content += f" ({esc(row['unit'])})"
            if row["state"] == "recorded":
                content += f'<input name="value_{row["id"]}" value="{esc(row["value"])}" required maxlength="10000">'
            else:
                content += f"<p>{esc(value(row))}</p>"
            content += "</label>"
            if counts[row["field"]] > 1:
                content += '<p class="missing">Multiple entries for this field. Editing this entry does not discard the others.</p>'
            content += f'<p class="muted">Source: {esc(source_label(row))}'
            if row["observed_on"]:
                content += f" · Observed {esc(row['observed_on'])}"
            content += (
                "</p><details><summary>Source notes &amp; earlier versions</summary>"
            )
            if row["qualification"]:
                content += f"<p>{esc(row['qualification'])}</p>"
            if row["method"]:
                content += f"<p>Method / calculation: {esc(row['method'])}</p>"
            content += f'<p class="muted">Original source reference: {esc(row["source"])} · Entered {esc(row["recorded_at"])}</p>'
            previous = row["supersedes_id"]
            while previous:
                old = dict(
                    record.db.execute(
                        "SELECT * FROM evidence WHERE id=?", (previous,)
                    ).fetchone()
                )
                content += f"<p>Earlier: {esc(value(old))} · {esc(old['source'])} · {esc(old['qualification'])}</p>"
                previous = old["supersedes_id"]
            content += "</details></section>"
        if any(r["state"] == "recorded" for r in rows):
            content += '<label>Why did you change it? (optional)<input name="reason" maxlength="2000" placeholder="e.g. Corrected from the original document"></label><button>Save changes</button>'
        content += "</form>"
    else:
        content += "<p>No details have been entered for this item yet.</p>"
    content += f'</section><section class="panel"><h2>Add something new</h2><p>Choose a field only when you have something to record. Blank worksheet cells are not a to-do list.</p><a class="button" href="/add?subject_id={sid}">Record a new observation / test</a></section>'
    return content


def history(record, circuit_id=None):
    subjects = {s["id"]: s for s in record.subjects()}
    if circuit_id is not None and record.subject(circuit_id)["kind"] != "circuit":
        raise ValueError("Choose a circuit or historical group.")
    groups = defaultdict(lambda: defaultdict(lambda: defaultdict(list)))
    for row in active(record):
        subject = subjects[row["subject_id"]]
        if subject["kind"] != "point":
            continue
        if circuit_id is not None and subject["parent_id"] != circuit_id:
            continue
        groups[(subject["parent_id"], row["observed_on"] or "Undated")][subject["id"]][
            row["field"]
        ].append(row)
    content = """<p><a href="/">← Installation record</a></p>
<p>Readings are grouped by historical circuit group and observation date. These are old records, not fresh tests or verified circuit maxima.</p>
<p class="banner">Correcting a raw value does not automatically recalculate other entries. Review the baseline, calculated result and calculation notes together.</p>"""
    for (parent, day), points in sorted(groups.items()):
        fields = list(
            dict.fromkeys(key for values in points.values() for key in values)
        )
        content += f'<section class="panel"><h2>{esc(subjects[parent]["label"])}</h2><p>{esc(day)} · {len(points)} locations</p><div class="table-scroll"><table><tr><th>Location</th>'
        content += (
            "".join(
                f"<th>{esc(REGISTRY[k]['label'])} {esc(REGISTRY[k]['unit'])}</th>"
                for k in fields
            )
            + "<th>Source / action</th></tr>"
        )
        for sid, values in points.items():
            content += f"<tr><td>{esc(subjects[sid]['label'])}</td>"
            for key in fields:
                content += (
                    "<td>"
                    + "<br>".join(esc(value(row)) for row in values.get(key, []))
                    + "</td>"
                )
            source = next(iter(values.values()))[0]["source"]
            content += f'<td><small>{esc(source)}</small><br><a href="/review/edit?subject_id={sid}">Correct this entry</a> · <a href="/add?subject_id={sid}">Record new test</a></td></tr>'
        content += "</table></div></section>"
    return (
        content
        if groups
        else content
        + '<section class="panel">No historical point readings in this selection.</section>'
    )
