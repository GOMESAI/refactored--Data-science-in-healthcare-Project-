# System Architecture — Health Data Science & Engineering Pipeline (SIH/SUS)

## 1. Architectural Overview

The **Health Data Acquisition Manager** operates directly inside the existing repository as the unified acquisition and execution harness for the 5-layer pipeline:

```text
[1] Acquisition Harness (acquisition/)
    ├── Local GUI: streamlit run acquisition/app.py
    └── Terminal CLI: python -m acquisition.cli <command>
            │
            ▼ (both invoke identical shared backend services)
    acquisition/services/
    ├── integrity_checker.py   (extension, size, SHA-256, DBC decompression probe)
    ├── file_manager.py        (manual import, original preservation, JSONL/log history)
    └── acquisition_service.py (Mode 1 Manual, Mode 2 Pilot FTP, Mode 3 Locked)
            │
            ▼
[2] Extraction & Transformation (src/)
    ├── extract_pilot.py       (pyreaddbc.dbc2dbf -> dbfread.DBF -> CSV / Parquet)
    ├── transform_clean.py     (MUNIC_RES, 0–17 filter, 5 age strata, ICD-10, rejected trace)
    └── validate_data.py       (blocking errors vs. non-blocking warnings)
            │
            ▼
[3] Storage Layers (data/)
    ├── data/raw/sihsus/       (preserved untouched .dbc + .meta.json sidecars)
    ├── data/processed/        (raw converted CSV / Parquet)
    └── data/validated/        (validated CSV / Parquet + *_rejected.csv traceability)
            │
            ▼
[4] SQL Modeling & Power BI (sql/ -> BI)
    ├── sql/schema.sql
    └── sql/epidemiological_queries.sql
```

## 2. Operating Modes

| Mode | Purpose | Safety Guardrail |
| --- | --- | --- |
| **Mode 1 (`MANUAL`)** | Import an official local `.dbc` file | Validates `.dbc` integrity, detects SHA-256 duplicates, preserves original |
| **Mode 2 (`PILOT_DOWNLOAD`)** | Download one selected UF + competency from `ftp.datasus.gov.br` | Verifies availability and byte size before promoting `.part` to `.dbc` |
| **Mode 3 (`FULL_EXTRACTION`)** | Future 2015–2025 historical series | **LOCKED / DISABLED** until pilot validation and explicit user approval |

## 3. Shared Execution & Audit Trail

Every pilot execution writes:
- `logs/execution_history.jsonl` (structured JSON lines with `execution_id`, `timestamp`, `pipeline_version`, `rules_version`, `uf`, `source_file`, `source_url`, `source_sha256`, `competency`, `extraction_mode`, `records_read`, `records_processed`, `reconciliation`, `validation_status`, `manifest_path`, `output_locations`, `errors`, `warnings`)
- `logs/manifests/<execution_id>.manifest.json` (`RUNNING` -> `COMPLETED`/`FAILED` execution manifest for interrupted-run detection)
- `logs/acquisition.log` (standard log stream)
- `docs/pilot_extraction_report.md` (technical report with stage-by-stage mathematical reconciliation, observed columns, and validation checks)
- `acquisition/services/dashboard_sync.py` (synchronized static snapshot for `PAINEL_ESTUDOS.html` and `index.html`)
