"""Append-only evidence and reproducible partial snapshots."""

import hashlib
import json
import sqlite3
from datetime import UTC, datetime
from pathlib import Path

from .domain import BANNER, REGISTRY, SUBJECTS, day, validate_evidence

SCHEMA = """
PRAGMA foreign_keys=ON;
CREATE TABLE IF NOT EXISTS subjects(
 id INTEGER PRIMARY KEY, kind TEXT NOT NULL, label TEXT NOT NULL,
 parent_id INTEGER REFERENCES subjects(id), provisional INTEGER NOT NULL DEFAULT 0,
 source_key TEXT UNIQUE, created_at TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS evidence(
 id INTEGER PRIMARY KEY, subject_id INTEGER NOT NULL REFERENCES subjects(id),
 field TEXT NOT NULL, kind TEXT NOT NULL, state TEXT NOT NULL,
 value TEXT, unit TEXT NOT NULL, observed_on TEXT, recorded_at TEXT NOT NULL,
 source TEXT NOT NULL, method TEXT NOT NULL, qualification TEXT NOT NULL,
 instrument_id INTEGER REFERENCES subjects(id),
 supersedes_id INTEGER UNIQUE REFERENCES evidence(id), source_key TEXT UNIQUE);
CREATE TABLE IF NOT EXISTS tasks(
 id INTEGER PRIMARY KEY, subject_id INTEGER NOT NULL REFERENCES subjects(id),
 field TEXT NOT NULL, description TEXT NOT NULL, created_at TEXT NOT NULL,
 resolution_evidence_id INTEGER REFERENCES evidence(id));
CREATE TABLE IF NOT EXISTS snapshots(
 id INTEGER PRIMARY KEY, created_at TEXT NOT NULL, payload TEXT NOT NULL,
 sha256 TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS imports(
 sha256 TEXT PRIMARY KEY, path TEXT NOT NULL, imported_at TEXT NOT NULL);
CREATE TRIGGER IF NOT EXISTS no_evidence_update BEFORE UPDATE ON evidence
 BEGIN SELECT RAISE(ABORT,'Evidence is append-only; add a correction.'); END;
CREATE TRIGGER IF NOT EXISTS no_evidence_delete BEFORE DELETE ON evidence
 BEGIN SELECT RAISE(ABORT,'Evidence is append-only.'); END;
CREATE TRIGGER IF NOT EXISTS no_subject_update BEFORE UPDATE ON subjects
 BEGIN SELECT RAISE(ABORT,'Subject identity is immutable in this version.'); END;
CREATE TRIGGER IF NOT EXISTS no_subject_delete BEFORE DELETE ON subjects
 BEGIN SELECT RAISE(ABORT,'Subject identity is immutable.'); END;
CREATE TRIGGER IF NOT EXISTS no_snapshot_update BEFORE UPDATE ON snapshots
 BEGIN SELECT RAISE(ABORT,'Snapshots are immutable.'); END;
CREATE TRIGGER IF NOT EXISTS no_snapshot_delete BEFORE DELETE ON snapshots
 BEGIN SELECT RAISE(ABORT,'Snapshots are immutable.'); END;
PRAGMA user_version=1;
"""


def now():
    return datetime.now(UTC).isoformat(timespec="microseconds")


class Record:
    def __init__(self, path, clock=now):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.db = sqlite3.connect(self.path)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version not in (0, 1):
            raise ValueError(f"Unsupported database schema {version}; expected 1.")
        self.db.executescript(SCHEMA)
        self.clock = clock

    def close(self):
        self.db.close()

    def subject(self, ident):
        row = self.db.execute("SELECT * FROM subjects WHERE id=?", (ident,)).fetchone()
        if row is None:
            raise ValueError("Subject not found.")
        return dict(row)

    def subjects(self):
        return [dict(r) for r in self.db.execute("SELECT * FROM subjects ORDER BY id")]

    def add_subject(
        self, kind, label, parent_id=None, provisional=False, source_key=None
    ):
        if kind not in SUBJECTS or not label.strip():
            raise ValueError("A subject needs a recognised kind and label.")
        if parent_id:
            parent = self.subject(parent_id)
            allowed = {
                "board": ("installation", "board"),
                "circuit": ("board", "installation"),
                "point": ("circuit",),
                "instrument": ("installation",),
            }
            if parent["kind"] not in allowed.get(kind, ()):
                raise ValueError("Invalid subject hierarchy.")
        elif kind not in ("installation", "instrument"):
            raise ValueError("Boards, circuits and points need a parent.")
        if len(label) > 240:
            raise ValueError("Subject labels must be at most 240 characters.")
        with self.db:
            cur = self.db.execute(
                "INSERT INTO subjects(kind,label,parent_id,provisional,source_key,created_at) VALUES(?,?,?,?,?,?)",
                (
                    kind,
                    label.strip(),
                    parent_id,
                    int(provisional),
                    source_key,
                    self.clock(),
                ),
            )
        return cur.lastrowid

    def add_evidence(self, data, *, commit=True):
        subject = self.subject(int(data["subject_id"]))
        clean = validate_evidence(data, subject["kind"])
        instrument = clean.get("instrument_id") or None
        if instrument and self.subject(int(instrument))["kind"] != "instrument":
            raise ValueError("Instrument reference must identify an instrument.")
        supersedes = clean.get("supersedes_id") or None
        if supersedes:
            previous = self.db.execute(
                "SELECT * FROM evidence WHERE id=?", (supersedes,)
            ).fetchone()
            if (
                not previous
                or previous["subject_id"] != subject["id"]
                or previous["field"] != clean["field"]
            ):
                raise ValueError(
                    "A correction must refer to the same subject and field."
                )
            if self.db.execute(
                "SELECT 1 FROM evidence WHERE supersedes_id=?", (supersedes,)
            ).fetchone():
                raise ValueError(
                    "That item already has a correction; correct the replacement instead."
                )
            if not clean["qualification"]:
                raise ValueError("A correction must explain what was corrected.")
        columns = (
            "subject_id",
            "field",
            "kind",
            "state",
            "value",
            "unit",
            "observed_on",
            "recorded_at",
            "source",
            "method",
            "qualification",
            "instrument_id",
            "supersedes_id",
            "source_key",
        )
        clean.update(
            subject_id=subject["id"],
            recorded_at=self.clock(),
            instrument_id=instrument,
            supersedes_id=supersedes,
        )
        values = [
            clean.get(c)
            or ("" if c in ("source", "method", "qualification", "unit") else None)
            for c in columns
        ]
        if any(isinstance(v, str) and len(v) > 10000 for v in values):
            raise ValueError("Evidence text is limited to 10,000 characters per field.")
        cur = self.db.execute(
            f"INSERT INTO evidence({','.join(columns)}) VALUES({','.join('?' for _ in columns)})",
            values,
        )
        if commit:
            self.db.commit()
        return cur.lastrowid

    def add_task(self, subject_id, field, description):
        subject = self.subject(int(subject_id))
        if field not in REGISTRY or subject["kind"] not in REGISTRY[field]["subjects"]:
            raise ValueError("Invalid task field.")
        if not description.strip() or len(description) > 3000:
            raise ValueError("Provide a task description of at most 3000 characters.")
        with self.db:
            cur = self.db.execute(
                "INSERT INTO tasks(subject_id,field,description,created_at) VALUES(?,?,?,?)",
                (subject_id, field, description, self.clock()),
            )
        return cur.lastrowid

    def resolve_task(self, task_id, evidence_id):
        task = self.db.execute("SELECT * FROM tasks WHERE id=?", (task_id,)).fetchone()
        evidence = self.db.execute(
            "SELECT * FROM evidence WHERE id=?", (evidence_id,)
        ).fetchone()
        if (
            not task
            or not evidence
            or (task["subject_id"], task["field"])
            != (evidence["subject_id"], evidence["field"])
        ):
            raise ValueError("Resolve a task with evidence for its subject and field.")
        if evidence["state"] not in ("recorded", "not_applicable"):
            raise ValueError("Missing evidence does not resolve a task.")
        if task["resolution_evidence_id"]:
            raise ValueError("Task already resolved.")
        with self.db:
            self.db.execute(
                "UPDATE tasks SET resolution_evidence_id=? WHERE id=?",
                (evidence_id, task_id),
            )

    def tasks(self):
        return [
            dict(r) for r in self.db.execute("SELECT * FROM tasks ORDER BY id DESC")
        ]

    def snapshot(
        self, form="eicr", observed_through=None, recorded_through=None, scope_id=None
    ):
        if form not in ("eic", "eicr", "minor"):
            raise ValueError("Unknown form family.")
        observed_through = day(observed_through)
        recorded_through = day(recorded_through)
        subjects = self.subjects()
        if scope_id:
            self.subject(int(scope_id))
            selected = {int(scope_id)}
            while True:
                expanded = selected | {
                    s["id"] for s in subjects if s["parent_id"] in selected
                }
                if expanded == selected:
                    break
                selected = expanded
            subjects = [s for s in subjects if s["id"] in selected]
        # Dates of registration constrain what was known, not when an asset physically existed.
        if recorded_through:
            subjects = [s for s in subjects if s["created_at"][:10] <= recorded_through]
        ids = {s["id"] for s in subjects}
        all_rows = [
            dict(r) for r in self.db.execute("SELECT * FROM evidence ORDER BY id")
        ]
        visible = [
            r
            for r in all_rows
            if r["subject_id"] in ids
            and (not recorded_through or r["recorded_at"][:10] <= recorded_through)
            and (
                not observed_through
                or not r["observed_on"]
                or r["observed_on"] <= observed_through
            )
        ]
        superseded = {r["supersedes_id"] for r in visible if r["supersedes_id"]}
        cells = []
        for subject in subjects:
            for field in REGISTRY.values():
                if (
                    subject["kind"] not in field["subjects"]
                    or form not in field["forms"]
                ):
                    continue
                rows = [
                    r
                    for r in visible
                    if r["subject_id"] == subject["id"] and r["field"] == field["key"]
                ]
                active = [r for r in rows if r["id"] not in superseded]
                recorded = [r for r in active if r["state"] == "recorded"]
                values = {(r["value"], r["unit"]) for r in recorded}
                states = {r["state"] for r in active}
                status = (
                    "no_evidence"
                    if not active
                    else "multiple_values"
                    if len(values) > 1
                    else "mixed_states"
                    if len(states) > 1
                    else next(iter(states))
                )
                issues = []
                if subject["provisional"]:
                    issues.append("Unresolved identity / historical grouping")
                if any(not r["observed_on"] for r in active):
                    issues.append(
                        "Observation date unknown; cannot place precisely in time"
                    )
                if any(r["kind"] in ("reported", "transcription") for r in active):
                    issues.append(
                        "Reported/transcribed evidence; not a fresh verified test"
                    )
                if any(
                    r["kind"] == "measurement" and not r["instrument_id"]
                    for r in active
                ):
                    issues.append("Measurement instrument not linked")
                if any(r["qualification"] for r in active):
                    issues.append("Read evidence qualifications")
                if len(active) > 1:
                    issues.append(
                        "Multiple observations retained; no automatic latest-wins selection"
                    )
                changes = [
                    r
                    for r in visible
                    if r["field"] == "configuration_change"
                    and r["id"] not in superseded
                    and r["state"] == "recorded"
                    and r["subject_id"] == subject["id"]
                ]
                if changes and field["key"] != "configuration_change":
                    issues.append(
                        "Configuration change recorded on this subject; review applicability"
                    )
                cells.append(
                    {
                        "subject": subject,
                        "field": field,
                        "status": status,
                        "issues": issues,
                        "evidence": active,
                        "superseded_evidence": [
                            r for r in rows if r["id"] in superseded
                        ],
                        "candidate_value": next(iter(values))[0]
                        if len(values) == 1 and states == {"recorded"}
                        else None,
                    }
                )
        return {
            "schema_version": 1,
            "mapping_version": "iet-a4-evidence-2",
            "banner": BANNER,
            "form": form,
            "generated_at": self.clock(),
            "observed_through": observed_through,
            "recorded_through": recorded_through,
            "scope_id": scope_id,
            "subjects": subjects,
            "cells": cells,
            "included_evidence_ids": [r["id"] for r in visible],
            "limitations": [
                "Partial field mapping, not the full IET inspection checklist or a compliance assessment.",
                "Different values may represent changes over time, not necessarily contradictions.",
                "Unknown observation dates are retained with a warning, not assigned to the snapshot date.",
                "No automatic age expiry, instrument-fitness judgement, test acceptance or EICR coding.",
                "Absence of a configuration change record does not establish that nothing changed.",
                "Configuration-change warnings currently apply to the subject itself, not inferred downstream effects.",
                "No signatures, issuance or assertions of adequate inspection coverage.",
            ],
        }

    def save_snapshot(self, **kwargs):
        snapshot = self.snapshot(**kwargs)
        payload = json.dumps(snapshot, sort_keys=True, ensure_ascii=False)
        digest = hashlib.sha256(payload.encode()).hexdigest()
        with self.db:
            cur = self.db.execute(
                "INSERT INTO snapshots(created_at,payload,sha256) VALUES(?,?,?)",
                (self.clock(), payload, digest),
            )
        return cur.lastrowid

    def saved(self, ident):
        row = self.db.execute("SELECT * FROM snapshots WHERE id=?", (ident,)).fetchone()
        if not row:
            raise ValueError("Snapshot not found.")
        if hashlib.sha256(row["payload"].encode()).hexdigest() != row["sha256"]:
            raise ValueError("Snapshot integrity check failed.")
        return json.loads(row["payload"])

    def import_legacy(self, path):
        """Idempotent source import, with append-only per-row keys for interrupted runs."""
        path = Path(path)
        blob = path.read_bytes()
        digest = hashlib.sha256(blob).hexdigest()
        if self.db.execute(
            "SELECT 1 FROM imports WHERE sha256=?", (digest,)
        ).fetchone():
            return False
        if self.db.execute("SELECT 1 FROM imports").fetchone():
            raise ValueError(
                "A different legacy master was already imported; reconcile changes explicitly."
            )
        data = json.loads(blob)
        prefix = "legacy:" + digest

        def subject(key, kind, label, parent=None, provisional=False):
            sk = prefix + ":" + key
            row = self.db.execute(
                "SELECT id FROM subjects WHERE source_key=?", (sk,)
            ).fetchone()
            return (
                row[0]
                if row
                else self.add_subject(kind, label, parent, provisional, sk)
            )

        def evidence(
            key,
            sid,
            field,
            value,
            kind="transcription",
            observed=None,
            source="house-record.json",
            method="",
            qualification="",
            instrument=None,
        ):
            sk = prefix + ":" + key
            if self.db.execute(
                "SELECT 1 FROM evidence WHERE source_key=?", (sk,)
            ).fetchone():
                return
            self.add_evidence(
                {
                    "subject_id": sid,
                    "field": field,
                    "value": str(value),
                    "kind": kind,
                    "state": "recorded",
                    "observed_on": observed,
                    "source": source,
                    "method": method,
                    "qualification": qualification,
                    "instrument_id": instrument,
                    "source_key": sk,
                }
            )

        house = subject("house", "installation", "House (identity to confirm)")
        inst = data["installation"]
        for field, key in [
            ("address", "address"),
            ("supply", "supply"),
            ("earthing", "earthing"),
            ("ze", "ze_reported_ohm"),
        ]:
            if inst.get(key) is not None:
                evidence(
                    "house:" + field,
                    house,
                    field,
                    inst[key],
                    kind="reported",
                    qualification="Imported historical context; original observation date unknown. Address inferred from repair letter; confirm identity."
                    if field == "address"
                    else "Reported, not independently verified.",
                )
        meter = subject("meter", "instrument", "Kewtech KT64DL / 8246082")
        evidence(
            "meter",
            meter,
            "instrument_assurance",
            "Repair request: resistance drift / frequent nulling",
            source="kewtech repair.docx",
            qualification="Repair completion and present verification unknown; letter modification date is not assumed repair/test date.",
        )
        groups = {}
        for group in data["provisional_groups"]:
            groups[group["sheet"]] = subject(
                group["id"], "circuit", group["description"], house, True
            )
        for row in data["historical_results"]:
            key = f"{row['sheet']}:{row['source_row']}"
            sid = subject(key, "point", row["location"], groups[row["sheet"]], True)
            source = f"{row['source']} / {row['sheet']} / row {row['source_row']}"
            note = "Historical source heading: R1 + R2. Test setup and exact present circuit identity unverified."
            for field, key_name in [
                ("raw_resistance", "raw_ohm"),
                ("lead_null", "baseline_ohm"),
                ("corrected_resistance", "calculated_raw_minus_baseline_ohm"),
            ]:
                if row.get(key_name) is not None:
                    calc = field == "corrected_resistance"
                    evidence(
                        key + ":" + field,
                        sid,
                        field,
                        row[key_name],
                        kind="calculation" if calc else "transcription",
                        observed=row["historical_date"],
                        source=source,
                        qualification=note,
                        method=f"raw {row['raw_ohm']} ohm minus baseline {row['baseline_ohm']} ohm; not a current R1+R2 result"
                        if calc
                        else "",
                    )
            if row["note"]:
                evidence(
                    key + ":note",
                    sid,
                    "historical_note",
                    row["note"],
                    observed=row["historical_date"],
                    source=source,
                    qualification="Historical note only; no EICR classification assigned.",
                )
        with self.db:
            self.db.execute(
                "INSERT INTO imports VALUES(?,?,?)", (digest, str(path), self.clock())
            )
        return True

    def backup(self, destination):
        destination = Path(destination)
        if destination.exists():
            raise ValueError("Backup destination already exists; choose a new file.")
        destination.parent.mkdir(parents=True, exist_ok=True)
        target = sqlite3.connect(destination)
        try:
            self.db.backup(target)
        finally:
            target.close()
