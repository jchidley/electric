"""Bounded browser/PDF test on a disposable database, never live house evidence.
uv run --no-project --with playwright --with pymupdf==2.0 python scripts/smoke_evidence_browser.py
"""

import json
import sys
import tempfile
import threading
from pathlib import Path

import pymupdf as pdf
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from electric_record.record import Record
from electric_record.web import EvidenceServer


def main():
    output = ROOT / "private/validation"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        database = Path(tmp) / "smoke.sqlite3"
        record = Record(database)
        record.import_legacy(ROOT / "private/forms/house-record.json")
        record.close()
        server = EvidenceServer(("127.0.0.1", 0), database)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch()
                page = browser.new_page(viewport={"width": 1365, "height": 1100})
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                base = f"http://127.0.0.1:{server.server_port}"
                page.goto(base)
                assert (
                    page.get_by_role("heading", name="Installation record").count() == 1
                )
                page.screenshot(path=str(output / "evidence-home.png"))
                assert page.get_by_text("Without evidence", exact=True).count() == 0
                page.goto(base + "/review/edit?subject_id=1")
                edit = page.locator('form[action="/review/save"]')
                address = edit.locator('input[name^="value_"]').first
                address.fill("Synthetic review address — disposable DB only")
                edit.get_by_role("button", name="Save changes").click()
                page.wait_for_url(base + "/review/edit?subject_id=1&saved=1")
                assert (
                    page.locator('input[name^="value_"]').first.input_value()
                    == "Synthetic review address — disposable DB only"
                )
                page.screenshot(path=str(output / "review-edit.png"), full_page=True)
                page.goto(base + "/history")
                assert (
                    page.get_by_role(
                        "link", name="Correct this entry", exact=True
                    ).count()
                    == 72
                )
                page.screenshot(path=str(output / "review-history.png"))
                page.goto(base + "/add?subject_id=1&field=ze")
                form = page.locator('form[action="/evidence"]')
                form.locator('[name="kind"]').select_option("reported")
                form.locator('[name="value"]').fill("0.21")
                form.locator('[name="observed_on"]').fill("2026-10-27")
                form.locator('[name="source"]').fill(
                    "UI TEST ONLY - disposable database"
                )
                form.locator('[name="qualification"]').fill(
                    "Synthetic browser check, not a house measurement"
                )
                form.get_by_role("button", name="Add evidence").click()
                page.wait_for_url(base + "/?scope_id=1")
                assert (
                    page.get_by_text("Different recorded values", exact=False).count()
                    >= 1
                )
                assert page.get_by_text("0.21 ohm", exact=False).count() >= 1
                page.goto(base + "/tasks?subject_id=1&field=psc")
                page.locator('[name="description"]').fill(
                    "UI TEST ONLY: retrieve an origin PSC result"
                )
                page.get_by_role("button", name="Add task").click()
                page.wait_for_url(base + "/tasks")
                assert (
                    page.get_by_text(
                        "UI TEST ONLY: retrieve an origin PSC result", exact=True
                    ).count()
                    == 1
                )
                for ident, kind in enumerate(("eicr", "eic", "minor"), 1):
                    page.goto(base + f"/worksheets?scope_id=1&form={kind}")
                    page.get_by_role("button", name="Freeze this snapshot").click()
                    page.wait_for_url(base + f"/snapshot?id={ident}")
                    page.locator("img").wait_for()
                    page.wait_for_function(
                        "document.querySelector('img').complete && document.querySelector('img').naturalWidth > 0"
                    )
                    assert (
                        page.get_by_text(
                            "original IET A4 worksheets", exact=False
                        ).count()
                        > 0
                    )
                    response = page.request.get(base + f"/snapshot.pdf?id={ident}")
                    assert response.status == 200
                    data = response.body()
                    assert data.startswith(b"%PDF")
                    (output / f"iet-browser-{kind}.pdf").write_bytes(data)
                    with pdf.open(stream=data, filetype="pdf") as document:
                        manifest = json.loads(
                            document.embfile_get("render-manifest.json")
                        )
                        snap = json.loads(document.embfile_get("snapshot.json"))
                        assert snap["form"] == kind
                        assert manifest["template_page_count"] >= 3
                    page.screenshot(
                        path=str(output / f"iet-browser-{kind}.png"), full_page=True
                    )
                page.goto(base + "/snapshot?id=1&page=4")
                page.wait_for_function(
                    "document.querySelector('img').complete && document.querySelector('img').naturalWidth > 0"
                )
                page.screenshot(
                    path=str(output / "iet-browser-schedule.png"), full_page=True
                )
                page.goto(base + "/snapshot-data?id=1")
                assert page.locator("details:not([open])").count() == 0
                page.set_viewport_size({"width": 390, "height": 844})
                page.goto(base + "/snapshot?id=1")
                page.wait_for_function(
                    "document.querySelector('img').complete && document.querySelector('img').naturalWidth > 0"
                )
                assert page.evaluate(
                    "document.documentElement.scrollWidth <= window.innerWidth"
                )
                page.screenshot(
                    path=str(output / "interface-mobile-preview.png"), full_page=True
                )
                for route, name in [
                    ("/", "home"),
                    ("/history", "history"),
                    ("/review/edit?subject_id=1", "edit"),
                    ("/worksheets", "worksheets"),
                    ("/add?subject_id=1&field=ze", "entry"),
                    ("/subjects", "subjects"),
                    ("/tasks", "tasks"),
                    ("/snapshots", "snapshots"),
                ]:
                    page.goto(base + route)
                    assert page.evaluate(
                        "document.documentElement.scrollWidth <= window.innerWidth"
                    ), route
                    page.screenshot(
                        path=str(output / f"interface-mobile-{name}.png"),
                        full_page=True,
                    )
                page.set_viewport_size({"width": 1365, "height": 1100})
                page.goto(base + "/add?subject_id=1&field=ze")
                page.screenshot(
                    path=str(output / "interface-entry.png"), full_page=True
                )
                assert not errors, errors
                browser.close()
                print(
                    "Browser smoke passed: entry, differing values, task, all three original-IET PDF downloads, exact-page preview, evidence detail view and mobile viewport."
                )
        finally:
            server.shutdown()
            server.server_close()
            thread.join()


if __name__ == "__main__":
    main()
