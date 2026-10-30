"""Local house evidence app. Run from the electric project root with uv."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from electric_record import views
from electric_record.record import Record
from electric_record.web import EvidenceServer


def main():
    parser = argparse.ArgumentParser(
        description="Partial electrical evidence, not certification"
    )
    parser.add_argument("--db", type=Path, default=ROOT / "private/evidence.sqlite3")
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser(
        "init", help="Create the database and import existing historical evidence"
    )
    init.add_argument(
        "--source", type=Path, default=ROOT / "private/forms/house-record.json"
    )
    serve = commands.add_parser("serve", help="Start local browser UI; Ctrl+C stops it")
    serve.add_argument("--port", type=int, default=8765)
    export = commands.add_parser(
        "snapshot",
        help="Freeze a snapshot and export original IET PDF + JSON + evidence HTML",
    )
    export.add_argument("--form", choices=["eic", "eicr", "minor"], default="eicr")
    export.add_argument("--scope-id", type=int)
    export.add_argument("--observed-through")
    export.add_argument("--recorded-through")
    pdf_export = commands.add_parser(
        "pdf", help="Render a saved snapshot on the original IET worksheets"
    )
    pdf_export.add_argument("snapshot_id", type=int)
    pdf_export.add_argument("--output", type=Path)
    backup = commands.add_parser(
        "backup", help="Create a consistent SQLite backup (no overwrite)"
    )
    backup.add_argument("destination", type=Path)
    args = parser.parse_args()
    if args.command != "init" and not args.db.exists():
        parser.error("Database not found. Run init first.")
    if args.command in ("serve", "snapshot", "pdf"):
        try:
            from electric_record.iet_pdf import open_template, save
        except ImportError:
            parser.error(
                "PDF support requires: uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py "
                + args.command
            )
    record = Record(args.db)
    try:
        if args.command == "init":
            if not args.source.is_file():
                parser.error(f"Missing import source: {args.source}")
            imported = record.import_legacy(args.source)
            print(
                "Historical evidence imported."
                if imported
                else "Source already imported; no duplicate evidence."
            )
            print(
                f"Database: {args.db}\nSubjects: {len(record.subjects())}\nEvidence: {record.db.execute('SELECT COUNT(*) FROM evidence').fetchone()[0]}"
            )
        elif args.command == "backup":
            record.backup(args.destination)
            print(f"Consistent database backup created: {args.destination}")
        elif args.command == "snapshot":
            template, _ = open_template(args.form)
            template.close()
            ident = record.save_snapshot(
                form=args.form,
                scope_id=args.scope_id,
                observed_through=args.observed_through,
                recorded_through=args.recorded_through,
            )
            snapshot = record.saved(ident)
            output = args.db.parent / "snapshots"
            output.mkdir(exist_ok=True)
            stem = output / f"snapshot-{ident:06}"
            stem.with_suffix(".json").write_text(json.dumps(snapshot, indent=2) + "\n")
            stem.with_suffix(".html").write_text(
                views.layout(
                    "Frozen electrical evidence worksheet",
                    views.worksheet(snapshot, True),
                )
            )
            save(snapshot, stem.with_suffix(".pdf"))
            print(
                f"Frozen snapshot #{ident}:\n{stem.with_suffix('.pdf')}\n{stem.with_suffix('.json')}\n{stem.with_suffix('.html')}\nOriginal IET A4 layout with evidence overlays and annex. Not for issue."
            )
        elif args.command == "pdf":
            snapshot = record.saved(args.snapshot_id)
            destination = (
                args.output
                or args.db.parent
                / "snapshots"
                / f"snapshot-{args.snapshot_id:06}-iet.pdf"
            )
            save(snapshot, destination)
            print(f"Original IET worksheet PDF: {destination}")
        elif args.command == "serve":
            server = EvidenceServer(("127.0.0.1", args.port), args.db)
            print(
                f"House evidence UI: http://127.0.0.1:{server.server_port}\nLocal/private only. Ctrl+C to stop.",
                flush=True,
            )
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass
            finally:
                server.server_close()
    finally:
        record.close()


if __name__ == "__main__":
    main()
