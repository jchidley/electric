"""Loopback-only, single-user evidence UI. No third-party web dependencies."""

import json
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlencode, urlsplit

from . import review, views
from .record import Record


def parameters(query):
    return {k: v[-1] for k, v in parse_qs(query, keep_blank_values=True).items()}


def snapshot_args(params):
    return {
        k: params.get(k) or None
        for k in ("observed_through", "recorded_through", "scope_id")
    } | {"form": params.get("form") or "eicr"}


class EvidenceServer(HTTPServer):
    def __init__(self, address, database):
        if address[0] != "127.0.0.1":
            raise ValueError(
                "This private, unauthenticated app may only bind to 127.0.0.1."
            )
        self.database = database
        self.token = secrets.token_urlsafe(32)
        self.pdf_cache = {}
        super().__init__(address, Handler)


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass  # do not log addresses, readings, tokens or request data

    def send(self, body, status=200, content_type="text/html; charset=utf-8"):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'none'; img-src 'self'; style-src 'unsafe-inline'; form-action 'self'; base-uri 'none'; frame-ancestors 'none'",
        )
        self.end_headers()
        self.wfile.write(body)

    def allowed_host(self):
        expected = f"127.0.0.1:{self.server.server_port}"
        return self.headers.get("Host") == expected

    def redirect(self, location):
        self.send_response(303)
        self.send_header("Location", location)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def pdf_for(self, snapshot_id, snapshot):
        # Cache immutable inputs only; no latest/live evidence is substituted.
        cache = self.server.pdf_cache
        if snapshot_id not in cache:
            from .iet_pdf import render

            cache[snapshot_id] = render(snapshot)
            if len(cache) > 8:
                del cache[next(iter(cache))]
        return cache[snapshot_id]

    def do_GET(self):
        if not self.allowed_host():
            return self.send("Use the printed 127.0.0.1 URL.", 403)
        record = None
        try:
            record = Record(self.server.database)
            url = urlsplit(self.path)
            params = parameters(url.query)
            token = self.server.token
            subjects = record.subjects()
            if url.path == "/":
                return self.send(
                    views.layout("Installation record", review.home(record))
                )
            if url.path == "/history":
                circuit = (
                    int(params["circuit_id"]) if params.get("circuit_id") else None
                )
                return self.send(
                    views.layout("Historical tests", review.history(record, circuit))
                )
            if url.path == "/review/edit":
                return self.send(
                    views.layout(
                        "Edit recorded details",
                        review.editor(
                            record,
                            int(params["subject_id"]),
                            token,
                            "Changes saved. Earlier versions are retained."
                            if params.get("saved")
                            else "",
                        ),
                    )
                )
            if url.path == "/worksheets":
                snapshot = record.snapshot(**snapshot_args(params))
                hidden = "".join(
                    f'<input type="hidden" name="{views.esc(k)}" value="{views.esc(v)}">'
                    for k, v in snapshot_args(params).items()
                    if v
                )
                content = views.filter_form(subjects, params)
                content += f'<form class="no-print" method="post" action="/snapshots">{views.token_input(token)}{hidden}<button>Freeze this snapshot</button> <a href="/export?{urlencode({k: v for k, v in snapshot_args(params).items() if v})}">Export current JSON</a></form>'
                content += views.worksheet(snapshot, params.get("show_empty") == "1")
                return self.send(views.layout("House electrical evidence", content))
            if url.path == "/export":
                # Empty filter values, not literal string "None".
                return self.send(
                    json.dumps(record.snapshot(**snapshot_args(params)), indent=2),
                    content_type="application/json",
                )
            if url.path == "/add":
                return self.send(
                    views.layout(
                        "Add dated evidence", views.add_form(subjects, token, params)
                    )
                )
            if url.path == "/subjects":
                return self.send(
                    views.layout(
                        "Installation subjects", views.subjects_view(subjects, token)
                    )
                )
            if url.path == "/tasks":
                return self.send(
                    views.layout(
                        "Follow-up tasks",
                        views.tasks_view(subjects, record.tasks(), token, params),
                    )
                )
            if url.path == "/snapshots":
                rows = record.db.execute(
                    "SELECT id,created_at,sha256 FROM snapshots ORDER BY id DESC"
                ).fetchall()
                content = '<div class="panel"><p>Frozen evidence selections on the original IET A4 worksheets. Open a snapshot to preview the exact pages or download its PDF. Worksheet dates are not inspection dates.</p>'
                content += (
                    "".join(
                        f'<section class="panel"><h2><a href="/snapshot?id={r["id"]}">Snapshot {r["id"]} →</a></h2><p class="muted">Saved {views.esc(r["created_at"])}</p><details class="technical"><summary>Source data &amp; integrity</summary><p><a href="/snapshot.json?id={r["id"]}">Download JSON</a></p><p>SHA-256 <code>{r["sha256"]}</code></p></details></section>'
                        for r in rows
                    )
                    + "</div>"
                )
                return self.send(views.layout("Saved snapshots", content))
            if url.path in (
                "/snapshot",
                "/snapshot.json",
                "/snapshot.pdf",
                "/snapshot-page.png",
                "/snapshot-data",
            ):
                snapshot = record.saved(int(params["id"]))
                if url.path.endswith(".json"):
                    return self.send(
                        json.dumps(snapshot, indent=2), content_type="application/json"
                    )
                ident = int(params["id"])
                if url.path == "/snapshot-data":
                    return self.send(
                        views.layout(
                            "Frozen evidence details", views.worksheet(snapshot, True)
                        )
                    )
                pdf_data, manifest = self.pdf_for(ident, snapshot)
                if url.path == "/snapshot.pdf":
                    return self.send(pdf_data, content_type="application/pdf")
                import pymupdf

                with pymupdf.open(stream=pdf_data, filetype="pdf") as document:
                    page_number = int(params.get("page") or "2")
                    if not 1 <= page_number <= len(document):
                        raise ValueError("Worksheet page is outside this PDF.")
                    if url.path == "/snapshot-page.png":
                        pixmap = document[page_number - 1].get_pixmap(
                            matrix=pymupdf.Matrix(1.5, 1.5)
                        )
                        return self.send(
                            pixmap.tobytes("png"), content_type="image/png"
                        )
                    content = views.iet_preview(
                        ident, snapshot, page_number, len(document), manifest
                    )
                return self.send(
                    views.layout("IET A4 worksheets — frozen evidence", content)
                )
            return self.send("Not found", 404)
        except ImportError:
            self.send(
                views.layout(
                    "PDF renderer unavailable",
                    "<p>Restart with: uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py serve</p>",
                ),
                503,
            )
        except (ValueError, KeyError, sqlite3.IntegrityError) as error:
            self.send(
                views.layout("Cannot show this view", f"<p>{views.esc(error)}</p>"), 400
            )
        finally:
            if record:
                record.close()

    def do_POST(self):
        expected = f"http://127.0.0.1:{self.server.server_port}"
        if not self.allowed_host() or self.headers.get("Origin") not in (
            None,
            expected,
        ):
            return self.send("Cross-origin requests are not allowed.", 403)
        if self.headers.get("Sec-Fetch-Site") == "cross-site":
            return self.send("Cross-site requests are not allowed.", 403)
        if (
            self.headers.get("Content-Type", "").split(";")[0]
            != "application/x-www-form-urlencoded"
        ):
            return self.send("Expected a form submission.", 415)
        record = None
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 65536:
                return self.send("Form body must be between 1 and 65536 bytes.", 413)
            params = parameters(self.rfile.read(length).decode("utf-8"))
            if not secrets.compare_digest(params.pop("token", ""), self.server.token):
                return self.send("Invalid form token. Reload the page.", 403)
            record = Record(self.server.database)
            path = urlsplit(self.path).path
            if path == "/review/save":
                sid = int(params["subject_id"])
                review.save_edits(record, sid, params)
                return self.redirect(f"/review/edit?subject_id={sid}&saved=1")
            if path == "/evidence":
                record.add_evidence(params)
                return self.redirect(
                    "/?" + urlencode({"scope_id": params["subject_id"]})
                )
            if path == "/subjects":
                record.add_subject(
                    params["kind"],
                    params["label"],
                    int(params["parent_id"]) if params.get("parent_id") else None,
                    params.get("provisional") == "1",
                )
                return self.redirect("/subjects")
            if path == "/tasks":
                record.add_task(
                    int(params["subject_id"]), params["field"], params["description"]
                )
                return self.redirect("/tasks")
            if path == "/resolve":
                record.resolve_task(int(params["task_id"]), int(params["evidence_id"]))
                return self.redirect("/tasks")
            if path == "/snapshots":
                ident = record.save_snapshot(**snapshot_args(params))
                return self.redirect(f"/snapshot?id={ident}")
            return self.send("Not found", 404)
        except (ValueError, KeyError, UnicodeError, sqlite3.IntegrityError) as error:
            self.send(
                views.layout(
                    "Entry not saved",
                    f"<p>{views.esc(error)}</p><p>Use your browser's Back button to correct the entry.</p>",
                ),
                400,
            )
        finally:
            if record:
                record.close()
