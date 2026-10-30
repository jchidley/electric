# Electric

Experiments in UK BS 7671 electrical calculations, now also a local collection of house electrical evidence and testing plans.

**Not suitable for real-world design or certification without competent verification.** The original Rust calculators are mostly AI-generated and have known defects.

## Local evidence app

A working browser app now stores dated evidence in SQLite, shows gaps and differing values, and produces frozen worksheets on the original IET A4 EIC, EICR and Minor Works PDF templates, with a dated evidence annex.

```bash
uv run --no-project --with pymupdf==2.0 python scripts/evidence_app.py serve
```

Open **http://127.0.0.1:8765**. The historical data is already imported locally. See **[the app guide](docs/evidence-app.md)** for entry, snapshots, exports, backup and current limitations. These are evidence worksheets, not issued certificates.

## Evidence and research

Start with **[the evidence and assessment index](docs/README.md)**:
- historical house and instrument testing records;
- current BS 7671:2018+A4:2026 sources and available tools;
- evidence gaps and a proposed whole-house testing system.

Personal originals and session histories are stored locally under `private/`, excluded from Git publication. No EICR or compliance conclusion has been issued.
