"""HTML views of evidence, not facsimiles or issued IET reports."""

from html import escape
from urllib.parse import urlencode

from .domain import BANNER, KINDS, REGISTRY, STATES, SUBJECTS


def esc(value):
    return escape(str(value if value is not None else ""), quote=True)


CSS = """
.review-row{display:flex;justify-content:space-between;gap:20px;padding:14px 0;border-bottom:1px solid var(--line)}.review-row p{margin:4px 0}.edit-field{padding:12px 0;border-bottom:1px solid var(--line)}.table-scroll{overflow-x:auto}.table-scroll table{min-width:650px}\n:root{color-scheme:light;--ink:#24312d;--muted:#64716b;--line:#dde2dc;--accent:#245e48;--paper:#fff;--bg:#f4f5f1}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font:14px/1.55 system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}
a{color:var(--accent);text-underline-offset:3px}a:hover{color:#163c2d}h1,h2,h3,p{margin-top:0}h1{font-size:27px;line-height:1.2;font-weight:650;letter-spacing:-.8px;margin-bottom:8px}h2{font-size:18px;line-height:1.4;letter-spacing:-.3px}h3{font-size:16px}
.app-header{background:#fff;border-bottom:1px solid var(--line)}.header-inner{max-width:1180px;margin:auto;padding:0 28px;display:flex;align-items:center;gap:40px;min-height:72px}
.brand{font-size:18px;font-weight:750;letter-spacing:-.6px;text-decoration:none;color:var(--ink);display:flex;align-items:center;gap:10px}.brand-mark{display:grid;place-items:center;width:30px;height:30px;background:var(--accent);color:white;border-radius:8px;font-size:19px}.local{margin-left:auto;color:var(--muted);font-size:12px;white-space:nowrap}
nav{display:flex;gap:6px;flex-wrap:wrap}nav a{padding:9px 12px;text-decoration:none;color:var(--muted);font-size:13px;font-weight:550;border-radius:6px}nav a:hover,nav a[aria-current=page]{background:#edf2ec;color:var(--accent)}
main{max-width:1180px;margin:32px auto;padding:0 28px}.page-heading{display:flex;justify-content:space-between;align-items:center;gap:20px;margin-bottom:25px}.eyebrow{text-transform:uppercase;letter-spacing:1.8px;font-size:10px;font-weight:700;color:var(--muted);margin-bottom:7px}.draft-note{font-size:12px;color:#796338;background:#f2eddf;border:1px solid #e8dfca;border-radius:30px;padding:6px 12px;white-space:nowrap}
.banner{background:#f7f2e7;border:1px solid #e9e0cf;border-radius:6px;padding:10px 14px;font-size:12px;color:#725e36}
.panel{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:22px;margin:18px 0}.panel>p:last-child{margin-bottom:0}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(240px,100%),1fr));gap:16px}
label{display:block;margin:8px 0;color:#435149;font-size:12px;font-weight:600}input,select,textarea,button{font:inherit;max-width:100%}input,select,textarea{display:block;width:100%;margin-top:6px;padding:10px 11px;border:1px solid #cdd6cd;border-radius:6px;background:#fff;color:var(--ink);min-width:0;font-size:14px}textarea{min-height:90px;resize:vertical}input[type=checkbox]{display:inline;margin-right:6px}
button,.button{display:inline-block;background:var(--accent);color:#fff;border:1px solid var(--accent);border-radius:6px;padding:9px 15px;font-size:13px;font-weight:600;text-decoration:none;cursor:pointer;margin:8px 0}button:hover,.button:hover{background:#194b38;color:#fff}
:focus-visible{outline:3px solid #a8bfa7;outline-offset:3px}.secondary{background:#fff;color:var(--accent);border-color:var(--line)}
small,.muted{color:var(--muted);font-size:12px}table{width:100%;border-collapse:collapse;background:#fff;font-size:13px}td,th{text-align:left;vertical-align:top;border-bottom:1px solid var(--line);padding:12px;overflow-wrap:anywhere}th{font-size:11px;text-transform:uppercase;letter-spacing:.6px;color:var(--muted)}
.badge{display:inline-block;background:#edf1ec;color:#53634f;border-radius:4px;padding:2px 7px;font:11px/1.6 system-ui,sans-serif}.warning{background:#f7f2e7}.missing{color:#8a5839;font-size:13px}.evidence{padding:12px 15px;margin-top:10px;border-left:2px solid #d4dfd2;background:#f8faf6;font-size:13px}
details{border-top:1px solid #edf0eb;padding:11px 0}summary{cursor:pointer;font-size:13px}summary strong{font-weight:550}details p{margin:10px 0}.value-preview{color:var(--muted);margin-left:10px;font-size:12px}code{overflow-wrap:anywhere;font-size:11px}
footer{max-width:1180px;margin:32px auto;padding:18px 28px;border-top:1px solid var(--line)}footer p{font-size:11px;color:var(--muted)}
.viewer-heading{display:flex;justify-content:space-between;align-items:center;gap:18px;margin-bottom:16px}.viewer-heading h2{margin:0;font-size:20px}.viewer-heading p{margin:3px 0 0;font-size:12px;color:var(--muted)}.viewer-actions{display:flex;align-items:center;gap:18px;font-size:13px}
.viewer{border:1px solid #d5dcd3;border-radius:10px;overflow:hidden;background:#e7ebe4}.viewer-toolbar{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:10px 18px;background:#fff;border-bottom:1px solid var(--line)}
.page-picker{display:flex;align-items:center;gap:8px}.page-picker label{margin:0}.page-picker select{margin:0;padding:7px 9px;max-width:220px;font-size:12px}.page-picker button{margin:0;padding:7px 11px}.page-nav{display:flex;gap:16px;align-items:center;font-size:12px}.sheet-stage{padding:30px;display:flex;justify-content:center}.sheet-stage img{display:block;width:100%;max-width:850px;height:auto;align-self:flex-start;background:#fff;box-shadow:0 3px 12px #263c2620}
.viewer-note{font-size:12px;color:var(--muted);margin:14px 0}.technical{font-size:12px;color:var(--muted)}.technical summary{font-size:12px}
.stats{display:grid;grid-template-columns:repeat(3,1fr);gap:20px;margin:20px 0}.stat strong{display:block;font-size:28px;letter-spacing:-1px;font-weight:600}.stat span{font-size:12px;color:var(--muted)}
@media(max-width:760px){.header-inner{padding:14px 18px;gap:12px;flex-wrap:wrap}.local{margin-left:auto}nav{order:3;width:100%;gap:2px}nav a{padding:7px 9px;font-size:12px}main{margin:24px auto;padding:0 16px}.page-heading{align-items:flex-start;flex-direction:column;gap:10px}h1{font-size:24px}.panel{padding:16px}.viewer-heading{align-items:flex-start;flex-direction:column;gap:8px}.viewer-toolbar{align-items:flex-start;flex-wrap:wrap;padding:12px}.page-picker{min-width:0}.page-nav{width:100%;justify-content:space-between}.sheet-stage{padding:12px}.viewer-actions{gap:12px}.stats{gap:10px}.stat strong{font-size:24px}td,th{padding:7px;font-size:11px}footer{padding:16px} }
@media print{body{font-size:10pt;background:white}.no-print,.app-header,.page-heading,nav,button,footer{display:none!important}main{margin:0;max-width:none;padding:0}.panel{border:0;padding:0}details>*{display:block}summary{display:block}tr{break-inside:avoid}.banner{border:1px solid black}a{color:inherit;text-decoration:none}h2{break-after:avoid}}
"""


def layout(title, content, message=""):
    links = [
        ("/", "Installation", "Installation record"),
        ("/history", "Historical tests", "Historical tests"),
        ("/worksheets", "Worksheets", "House electrical evidence"),
        ("/tasks", "Follow-up tasks", "Follow-up tasks"),
        ("/snapshots", "Saved snapshots", "Saved snapshots"),
    ]
    navigation = "".join(
        f'<a href="{path}"'
        + (
            ' aria-current="page"'
            if title == match or (path == "/snapshots" and "frozen" in title.lower())
            else ""
        )
        + f">{label}</a>"
        for path, label, match in links
    )
    display_title = (
        "Worksheet preview" if title == "IET A4 worksheets — frozen evidence" else title
    )
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title><style>{CSS}</style></head>
<body><header class="app-header"><div class="header-inner">
<a class="brand" href="/"><span class="brand-mark" aria-hidden="true">ϟ</span>Electric<span class="muted"> / House record</span></a>
<nav aria-label="Main navigation">{navigation}</nav><span class="local">Local &amp; private</span>
</div></header><main id="main">
<div class="page-heading"><div><p class="eyebrow">Installation record</p><h1>{esc(display_title)}</h1></div>
<span class="draft-note" title="{esc(BANNER)}">Evidence only · Not for issue</span></div>
{f'<p class="banner" role="status">{esc(message)}</p>' if message else ""}{content}
</main><footer><p>Stored on this device · Evidence is not a safety assessment · Keep a database backup</p></footer></body></html>"""


def options(values, selected=""):
    return "".join(
        f'<option value="{esc(v)}" {"selected" if str(v) == str(selected) else ""}>{esc(label)}</option>'
        for v, label in values
    )


def token_input(token):
    return f'<input type="hidden" name="token" value="{esc(token)}">'


def filter_form(subjects, params):
    return f"""<form class="panel no-print" method="get"><div class="grid">
<label>Worksheet family<select name="form">{options([(x, x.upper()) for x in ("eicr", "eic", "minor")], params.get("form", "eicr"))}</select></label>
<label>Scope (includes descendants)<select name="scope_id"><option value="">All registered subjects</option>{options([(s["id"], s["label"]) for s in subjects], params.get("scope_id", ""))}</select></label>
<label>Observed through<input type="date" name="observed_through" value="{esc(params.get("observed_through", ""))}"></label>
<label>Recorded through<input type="date" name="recorded_through" value="{esc(params.get("recorded_through", ""))}"></label></div>
<p><small>Dates are independent. Unknown observation dates remain visible and flagged. Blank cutoffs include all available evidence.</small></p>
<label><input style="width:auto" type="checkbox" name="show_empty" value="1" {"checked" if params.get("show_empty") else ""}> Show every empty mapped field (including test points)</label>
<button>View snapshot</button></form>"""


def evidence_html(row):
    value = esc(row["value"]) if row["state"] == "recorded" else esc(row["state"])
    return f"""<div class="evidence"><strong>#{row["id"]} · {value} {esc(row["unit"])}</strong>
 <span class="badge">{esc(row["kind"])}</span>
<br><small>Observed: {esc(row["observed_on"] or "unknown")} · Recorded: {esc(row["recorded_at"])}</small>
<br>Source: {esc(row["source"])}
{f"<br>Method/inputs: {esc(row['method'])}" if row["method"] else ""}
{f"<br>Qualification: {esc(row['qualification'])}" if row["qualification"] else ""}
{f"<br>Instrument subject #{row['instrument_id']}" if row["instrument_id"] else ""}
{f"<br>Corrects evidence #{row['supersedes_id']}" if row["supersedes_id"] else ""}</div>"""


def worksheet(snapshot, show_empty=False):
    cells = snapshot["cells"]
    present = sum(bool(c["evidence"]) for c in cells)
    multiple = sum(c["status"] in ("multiple_values", "mixed_states") for c in cells)
    content = f"""<section class="panel"><h2>Evidence overview <span class="badge">{esc(snapshot["form"].upper())}</span></h2>
<div class="stats"><div class="stat"><strong>{present}</strong><span>Fields with evidence</span></div>

<div class="stat"><strong>{multiple}</strong><span>Differing values / states</span></div></div>
<p class="muted">Registered subjects only. These counts are not a completeness or safety score.</p>
<details {"open" if show_empty else ""}><summary>Scope, dates &amp; mapping limitations</summary>
<p>Generated {esc(snapshot["generated_at"])}. Observed through: {esc(snapshot["observed_through"] or "unrestricted")}.
Recorded through: {esc(snapshot["recorded_through"] or "unrestricted")}.</p>
<p>Mappings are a starter subset, not the full IET schedule. Unregistered circuits and uninspected locations cannot appear in these counts.
No age-based expiry or automatic field approval is applied.</p></details></section>"""
    current = None
    for cell in cells:
        subject = cell["subject"]
        # Missing cells are opt-in, not an onboarding backlog.
        if not show_empty and not cell["evidence"]:
            continue
        if current != subject["id"]:
            if current is not None:
                content += "</section>"
            current = subject["id"]
            content += f'<section class="panel"><h2>#{current} {esc(subject["label"])} <small>({esc(subject["kind"])})</small></h2>'
            if subject["provisional"]:
                content += '<p class="banner">Historical/provisional identity — mapping to the current installation is unresolved.</p>'
        field = cell["field"]
        preview = ""
        if len(cell["evidence"]) == 1 and cell["evidence"][0]["state"] == "recorded":
            row = cell["evidence"][0]
            value = str(row["value"])
            preview = f'<span class="value-preview">{esc(value[:90])}{"…" if len(value) > 90 else ""} {esc(row["unit"])}</span>'
        content += f'<details {"open" if show_empty else ""}><summary><strong>{esc(field["label"])}</strong> <span class="badge">{esc(cell["status"])}</span>{preview}</summary>'
        content += "".join(
            f'<p class="missing">{esc(issue)}</p>' for issue in cell["issues"]
        )
        if cell["evidence"]:
            content += "".join(evidence_html(row) for row in cell["evidence"])
        else:
            content += (
                f"<p>No evidence. Possible follow-up: {esc(field['follow_up'])}</p>"
            )
        if cell["superseded_evidence"]:
            content += (
                f"<details {'open' if show_empty else ''}><summary>Preserved corrected evidence</summary>"
                + "".join(evidence_html(r) for r in cell["superseded_evidence"])
                + "</details>"
            )
        query = urlencode({"subject_id": subject["id"], "field": field["key"]})
        content += f'<p class="no-print"><a href="/add?{query}">Add evidence / correction</a> · <a href="/tasks?{query}">Plan follow-up</a></p></details>'
    if current is not None:
        content += "</section>"
    content += (
        '<section class="panel"><h2>Limitations</h2><ul>'
        + "".join(f"<li>{esc(x)}</li>" for x in snapshot["limitations"])
        + "</ul></section>"
    )
    return content


def add_form(subjects, token, params):
    selected = next(
        (s for s in subjects if str(s["id"]) == str(params.get("subject_id", ""))), None
    )
    instrument_options = [
        (s["id"], s["label"]) for s in subjects if s["kind"] == "instrument"
    ]
    # Server validation enforces scope; JS merely narrows options for convenience.
    fields = [
        (
            k,
            f"{v['label']} [{', '.join(v['subjects'])}]"
            + (f" — {v['unit']}" if v["unit"] else ""),
        )
        for k, v in REGISTRY.items()
    ]
    fields = [
        f
        for f in fields
        if selected is None or selected["kind"] in REGISTRY[f[0]]["subjects"]
    ]
    subject_id = params.get("subject_id", "")
    return f"""<div class="panel"><p>Evidence is append-only. A fresh observation does not overwrite an old result.
Use “corrects” only to fix a previous entry for the same subject and field, not to hide a valid historical reading.
No tests are performed by this app.</p>
<form method="get"><label>Choose subject first<select name="subject_id">{options([(s["id"], s["label"]) for s in subjects], subject_id)}</select></label><button>Choose subject / refresh fields</button></form></div>
<form class="panel" method="post" action="/evidence">{token_input(token)}
<div class="grid"><label>Subject<select name="subject_id">{options([(s["id"], s["label"]) for s in subjects], subject_id)}</select></label>
<label>Field<select name="field">{options(fields, params.get("field", ""))}</select></label>
<label>Evidence kind<select name="kind">{options([(x, x) for x in KINDS], "observation")}</select></label>
<label>State<select name="state">{options([(x, x) for x in STATES])}</select></label>
<label>Observed on (leave blank if unknown)<input type="date" name="observed_on"></label>
<label>Value (unit specified by field)<input name="value" maxlength="10000"></label>
<label>Instrument (if established)<select name="instrument_id"><option value="">Unknown / not linked</option>{options(instrument_options)}</select></label>
<label>Corrects evidence ID (optional)<input name="supersedes_id" type="number" min="1"></label></div>
<label>Source / operator reference<input name="source" required maxlength="10000"></label>
<label>Method, conditions or calculation inputs<textarea name="method" maxlength="10000"></textarea></label>
<label>Coverage / uncertainty / reason<textarea name="qualification" maxlength="10000"></textarea></label>
<p><small>Measurements require a date and method. For an undated historical source, use transcription.
Numeric fields accept non-negative decimals only; put “greater than”, limits and other qualifications here, not into an unqualified numeric result.</small></p>
<button>Add evidence</button></form>"""


def subjects_view(subjects, token):
    rows = "".join(
        f"<tr><td>{s['id']}</td><td>{esc(s['label'])}</td><td>{s['kind']}</td><td>{s['parent_id'] or ''}</td><td>{'provisional' if s['provisional'] else 'registered (not verified)'}</td></tr>"
        for s in subjects
    )
    return f"""<div class="panel"><p>Register physical identities before adding evidence. “Registered” does not mean independently verified.
Existing historical groups are provisional. This version does not automatically merge or remap them.</p>
<form method="post" action="/subjects">{token_input(token)}<div class="grid">
<label>Kind<select name="kind">{options([(x, x) for x in SUBJECTS])}</select></label>
<label>Label<input name="label" required maxlength="240"></label>
<label>Parent<select name="parent_id"><option value="">None (installation/instrument only)</option>{options([(s["id"], s["label"]) for s in subjects])}</select></label></div>
<label><input style="width:auto" type="checkbox" name="provisional" value="1"> Provisional / identity not established</label><button>Add subject</button></form></div>
<table><tr><th>ID</th><th>Label</th><th>Kind</th><th>Parent</th><th>Status</th></tr>{rows}</table>"""


def iet_preview(ident, snapshot, page_number, total_pages, manifest):
    original_pages = manifest["template_page_count"]
    previous = (
        f'<a href="/snapshot?id={ident}&page={page_number - 1}" rel="prev">← Previous page</a>'
        if page_number > 1
        else '<span class="muted">← Previous page</span>'
    )
    following = (
        f'<a href="/snapshot?id={ident}&page={page_number + 1}" rel="next">Next page →</a>'
        if page_number < total_pages
        else '<span class="muted">Next page →</span>'
    )
    family = "Minor Works" if snapshot["form"] == "minor" else snapshot["form"].upper()
    return f"""<section aria-label="Worksheet preview">
<div class="viewer-heading"><div><h2>{esc(family)} worksheet</h2><p>Snapshot {ident} · original IET A4 worksheets</p></div>
<div class="viewer-actions"><a href="/snapshot-data?id={ident}">Evidence details and gaps</a><a class="button" href="/snapshot.pdf?id={ident}">Download PDF</a></div></div>
<div class="viewer"><div class="viewer-toolbar">
<form class="page-picker" method="get" action="/snapshot"><input type="hidden" name="id" value="{ident}">
<label for="page">Page</label><select id="page" name="page">{options([(i, f"{i} — " + ("Evidence annex" if i > original_pages else "IET worksheet / guidance")) for i in range(1, total_pages + 1)], page_number)}</select>
<button class="secondary">Show page</button></form>
<div class="page-nav">{previous}<span>{page_number} / {total_pages}</span>{following}</div></div>
<div class="sheet-stage"><img src="/snapshot-page.png?id={ident}&page={page_number}" alt="Original IET worksheet page {page_number}, populated with qualified evidence"></div></div>
<p class="viewer-note">Print from the PDF for the original layout. Blank fields are not a pass or N/A. Starred values refer to the dated evidence annex.</p>
<details class="technical"><summary>About this snapshot &amp; source files</summary><p>Frozen evidence, not an issued certificate. Original headings, tables, inspection checklists and guidance are retained.</p>
<p>{original_pages} worksheet/guidance pages, followed by the evidence annex.</p>
<p><a href="/snapshot.json?id={ident}">Download snapshot JSON</a></p>
<p>Original template SHA-256: <code>{esc(manifest["template_sha256"])}</code></p></details></section>"""


def tasks_view(subjects, tasks, token, params):
    selected = params.get("field", "")
    follow = REGISTRY.get(selected, {}).get("follow_up", "")
    content = f"""<form class="panel" method="post" action="/tasks">{token_input(token)}<div class="grid">
<label>Subject<select name="subject_id">{options([(s["id"], s["label"]) for s in subjects], params.get("subject_id", ""))}</select></label>
<label>Field<select name="field">{options([(k, v["label"]) for k, v in REGISTRY.items()], selected)}</select></label></div>
<label>Follow-up and prerequisites<textarea required name="description">{esc(follow)}</textarea></label>
<p>Prefer inspection/document retrieval when sufficient. Any electrical testing needs competent planning, appropriate instruments and safe isolation.</p>
<button>Add task</button></form>"""
    for task in tasks:
        content += f'<div class="panel"><h3>Task #{task["id"]} · subject #{task["subject_id"]} · {esc(task["field"])}</h3><p>{esc(task["description"])}</p>'
        if task["resolution_evidence_id"]:
            content += f"<p>Linked completion evidence: #{task['resolution_evidence_id']}. This is task closure, not electrical acceptance.</p>"
        else:
            content += f'<form method="post" action="/resolve">{token_input(token)}<input type="hidden" name="task_id" value="{task["id"]}"><label>Resolve with evidence ID<input type="number" min="1" required name="evidence_id"></label><button>Link completion evidence</button></form>'
        content += "</div>"
    return content
