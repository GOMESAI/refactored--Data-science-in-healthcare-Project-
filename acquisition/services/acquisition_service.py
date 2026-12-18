"""Shared acquisition and pilot extraction orchestrator for CLI and local UI."""

import ftplib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, List, Optional
import time

from acquisition.services.dashboard_sync import sync_dashboard_from_latest
from acquisition.services.file_manager import (
    find_duplicate_execution,
    import_manual_dbc,
    record_execution_event,
    write_execution_manifest,
)
from acquisition.services.integrity_checker import (
    compute_sha256,
    find_duplicate_by_hash,
    validate_dbc_file,
)
from acquisition.services.coverage_checker import build_coverage_matrix
from src.annual_analytics import ANNUAL_ANALYTICS_VERSION, load_annual_analytics_from_disk
from src.epidemiological_analytics import (
    compute_epidemiological_expansion,
    export_plausibility_audit_artifacts,
)
from src.extract_pilot import export_dataframe, load_config, read_dbc_to_dataframe
from src.historical_analytics import HISTORICAL_ANALYTICS_VERSION, load_historical_analytics_from_disk
from src.sql_warehouse import build_sql_warehouse
from src.transform_clean import ETL_VERSION, RULES_VERSION, transform_with_rejected
from src.validate_data import validate_admissions_dataset

PIPELINE_VERSION = ETL_VERSION
FULL_EXTRACTION_CONFIRM_PHRASE = "AUTHORIZE_FULL_2015_2025"

MODE_MANUAL = "MANUAL"
MODE_PILOT_DOWNLOAD = "PILOT_DOWNLOAD"
MODE_ANNUAL_COHORT = "ANNUAL_PILOT_12M"
MODE_FULL_EXTRACTION = "FULL_EXTRACTION"

DEFAULT_FTP_HOST = "ftp.datasus.gov.br"
DEFAULT_FTP_DIR = "/dissemin/publicos/SIHSUS/200801_/Dados"


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def build_rd_filename(uf: str, year: int, month: int) -> str:
    """Build official SIH/SUS Reduced AIH filename (e.g. RDMG2401.dbc)."""
    uf_clean = str(uf).strip().upper()
    if len(uf_clean) != 2 or not uf_clean.isalpha():
        raise ValueError(f"Invalid UF code '{uf}': expected 2 letters (e.g., MG).")
    if year < 2008 or year > 2030:
        raise ValueError(f"Unsupported year {year} for SIH/SUS 200801_ directory.")
    if month < 1 or month > 12:
        raise ValueError(f"Invalid month {month}: expected 1..12.")
    return f"RD{uf_clean}{str(year)[-2:]}{month:02d}.dbc"


def build_official_ftp_url(
    uf: str,
    year: int,
    month: int,
    host: str = DEFAULT_FTP_HOST,
    directory: str = DEFAULT_FTP_DIR,
) -> str:
    """Build official DATASUS FTP URL for a single SIH/SUS competency."""
    filename = build_rd_filename(uf, year, month)
    dir_clean = directory.rstrip("/")
    return f"ftp://{host}{dir_clean}/{filename}"


def check_remote_availability(
    uf: str,
    year: int,
    month: int,
    host: str = DEFAULT_FTP_HOST,
    directory: str = DEFAULT_FTP_DIR,
    timeout: int = 20,
    ftp_factory: Callable[..., ftplib.FTP] = ftplib.FTP,
) -> Dict[str, object]:
    """Verify whether a single competency DBC exists on the official DATASUS FTP server."""
    filename = build_rd_filename(uf, year, month)
    url = build_official_ftp_url(uf, year, month, host=host, directory=directory)
    try:
        with ftp_factory(host, timeout=timeout) as ftp:
            ftp.login()
            ftp.cwd(directory)
            files = ftp.nlst()
            matched = next((f for f in files if Path(f).name.upper() == filename.upper()), None)
            if not matched:
                return {
                    "available": False,
                    "filename": filename,
                    "url": url,
                    "size_bytes": None,
                    "error": f"File {filename} not listed in {directory}.",
                }
            size_bytes = ftp.size(matched)
            return {
                "available": True,
                "filename": Path(matched).name,
                "url": url,
                "size_bytes": size_bytes,
                "error": None,
            }
    except Exception as exc:
        return {
            "available": False,
            "filename": filename,
            "url": url,
            "size_bytes": None,
            "error": f"DATASUS connection error: {exc}",
        }


def download_pilot_competency(
    uf: str,
    year: int,
    month: int,
    raw_dir: Path,
    host: str = DEFAULT_FTP_HOST,
    directory: str = DEFAULT_FTP_DIR,
    timeout: int = 60,
    verify_decompress: bool = True,
    ftp_factory: Callable[..., ftplib.FTP] = ftplib.FTP,
) -> Dict[str, object]:
    """Mode 2: Controlled download of ONE selected SIH/SUS competency DBC file."""
    avail = check_remote_availability(
        uf, year, month, host=host, directory=directory, timeout=min(timeout, 25), ftp_factory=ftp_factory
    )
    if not avail["available"]:
        raise RuntimeError(avail["error"] or "Requested competency is not available.")

    dest_dir = Path(raw_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)
    remote_name = str(avail["filename"])
    expected_size = avail["size_bytes"]
    part_path = dest_dir / f"{remote_name}.part"
    final_path = dest_dir / remote_name

    try:
        with ftp_factory(host, timeout=timeout) as ftp:
            ftp.login()
            ftp.cwd(directory)
            with part_path.open("wb") as fh:
                ftp.retrbinary(f"RETR {remote_name}", fh.write)

        downloaded_size = part_path.stat().st_size
        if downloaded_size == 0:
            raise ValueError("Downloaded file is empty (0 bytes).")
        if expected_size is not None and downloaded_size != int(expected_size):
            raise ValueError(
                f"Incomplete download: expected {expected_size} bytes, received {downloaded_size} bytes."
            )

        sha256 = compute_sha256(part_path)
        duplicate = find_duplicate_by_hash(dest_dir, sha256)
        if duplicate is not None:
            part_path.unlink(missing_ok=True)
            return {
                "status": "duplicate",
                "file_path": str(duplicate),
                "url": avail["url"],
                "sha256": sha256,
                "size_bytes": downloaded_size,
                "acquired_at": _utc_now_iso(),
            }

        # Rename .part -> .dbc only after size & duplicate verification
        if final_path.exists():
            final_path = dest_dir / f"{Path(remote_name).stem}_{sha256[:8]}.dbc"
        part_path.replace(final_path)

        integrity = validate_dbc_file(final_path, verify_decompress=verify_decompress)
        if not integrity.valid:
            final_path.unlink(missing_ok=True)
            raise ValueError(f"Downloaded DBC failed integrity check: {integrity.error}")

        meta = {
            "filename": final_path.name,
            "imported_path": str(final_path.resolve()),
            "source_origin": str(avail["url"]),
            "competency": f"{year:04d}-{month:02d}",
            "uf": uf.upper(),
            "imported_at": _utc_now_iso(),
            "sha256": sha256,
            "size_bytes": downloaded_size,
        }
        (dest_dir / f"{final_path.name}.meta.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8"
        )
        return {
            "status": "downloaded",
            "file_path": str(final_path),
            "url": avail["url"],
            "sha256": sha256,
            "size_bytes": downloaded_size,
            "acquired_at": meta["imported_at"],
        }
    except Exception:
        part_path.unlink(missing_ok=True)
        raise


def _load_companion_meta(dbc_path: Path, default_uf: str) -> Dict[str, Optional[str]]:
    """Read companion .meta.json if present for source URL and UF traceability."""
    meta_path = dbc_path.with_name(f"{dbc_path.name}.meta.json")
    info: Dict[str, Optional[str]] = {"source_url": None, "uf": default_uf}
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            origin = str(meta.get("source_origin") or "")
            info["source_url"] = origin if origin.startswith(("ftp://", "http://", "https://")) else None
            info["uf"] = str(meta.get("uf") or default_uf).upper()
        except (OSError, json.JSONDecodeError):
            pass
    return info


def _write_pilot_report(
    report_path: Path,
    execution_event: Dict[str, object],
    audit_counts: Dict[str, object],
    validation_dict: Dict[str, object],
    columns_found: list[str],
    epidemio_analytics: Optional[Dict[str, object]] = None,
) -> Path:
    """Generate docs/pilot_extraction_report.md with balanced stage-by-stage reconciliation."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    checks_rows = "\n".join(
        f"| `{c['check']}` | {c['status']} | {c['detail']} |"
        for c in validation_dict.get("checks", [])
    )
    errors_md = "\n".join(f"- {e}" for e in execution_event.get("errors", [])) or "- None"
    warnings_md = "\n".join(f"- {w}" for w in execution_event.get("warnings", [])) or "- None"
    cols_md = ", ".join(f"`{c}`" for c in columns_found)

    raw_rows = int(audit_counts.get("raw_rows", 0))
    s1_rej = int(audit_counts.get("rejected_stage_1_geography", 0))
    after_m = int(audit_counts.get("after_munic_res_filter", 0))
    s2_rej = int(audit_counts.get("rejected_stage_2_age", 0))
    after_a = int(audit_counts.get("after_age_0_17_filter", 0))
    s3_rej = int(audit_counts.get("rejected_stage_3_dates", 0))
    after_d = int(audit_counts.get("after_date_validation", 0))
    s4_rej = int(audit_counts.get("rejected_stage_4_quality", 0))
    final_v = int(audit_counts.get("final_validated_rows", after_d - s4_rej))
    target_rej = int(audit_counts.get("rejected_target_municipality", s2_rej + s3_rej + s4_rej))
    uniq_rej = int(audit_counts.get("rejected_rows", 0))
    multi_total = int(audit_counts.get("multiple_rejection_records_total", 0))
    multi_target = int(audit_counts.get("multiple_rejection_records_target", 0))
    date_diag = audit_counts.get("date_diagnostics") or {}
    excl_cat = audit_counts.get("exclusion_categories") or {}
    balanced = bool(audit_counts.get("reconciliation_balanced", False))

    rule_events = audit_counts.get("rejection_events_by_rule") or {}
    target_rule_events = audit_counts.get("target_rejection_events_by_rule") or {}
    rules_rows = "\n".join(
        f"| `{rule}` | {cnt} | {target_rule_events.get(rule, 0)} |"
        for rule, cnt in rule_events.items()
    )

    ep_rec = (epidemio_analytics or {}).get("reconciliation") or {}
    los_sub = (epidemio_analytics or {}).get("length_of_stay", {}).get("by_chapter_v_subgroup") or []
    los_rows = "\n".join(
        f"| {r['labelEn']} | {r['aih_count']} | {r['valid_los_count']} | {r['total_days']} | "
        f"{r['mean_days'] if r['mean_days'] is not None else 'N/A'} | "
        f"{r['median_days'] if r['median_days'] is not None else 'N/A'} | "
        f"{r['min_days'] if r['min_days'] is not None else 'N/A'}–{r['max_days'] if r['max_days'] is not None else 'N/A'} |"
        for r in los_sub
    ) or "| (not computed) | 0 | 0 | 0 | N/A | N/A | N/A |"

    content = f"""# Pilot Extraction Technical Report

- **Execution ID:** `{execution_event['execution_id']}`
- **Timestamp (UTC):** {execution_event['timestamp']}
- **Pipeline / Rules Version:** `{execution_event.get('pipeline_version', PIPELINE_VERSION)}` / `{execution_event.get('rules_version', RULES_VERSION)}`
- **State / Competency:** `{execution_event.get('uf', 'MG')}` / `{execution_event['competency']}`
- **Source File:** `{execution_event['source_file']}` ({execution_event.get('size_bytes', 0)} bytes)
- **Source SHA-256:** `{execution_event.get('source_sha256', '')}`
- **Decompression Verified:** `{execution_event.get('decompression_ok', True)}`
- **Source URL:** `{execution_event.get('source_url') or 'local_manual_import'}`
- **Extraction Mode:** `{execution_event['extraction_mode']}`
- **Validation Status:** `{execution_event['validation_status']}`
- **Reconciliation Balanced:** `{balanced}`

## 1. Stage-by-Stage Mathematical Reconciliation

| Processing Stage | Records Remaining | Rejected in Stage | Mathematical Verification |
| --- | ---: | ---: | --- |
| Stage 0 · Raw AIH records read (`{execution_event.get('uf', 'MG')}`) | {raw_rows} | 0 | Input total |
| Stage 1 · Primary geography (`MUNIC_RES` filter) | {after_m} | {s1_rej} | `{raw_rows} - {s1_rej} = {after_m}` |
| Stage 2 · Age range `0–17` (`COD_IDADE` + `IDADE`) | {after_a} | {s2_rej} | `{after_m} - {s2_rej} = {after_a}` |
| Stage 3 · Date consistency (`DT_SAIDA >= DT_INTER`) | {after_d} | {s3_rej} | `{after_a} - {s3_rej} = {after_d}` |
| Stage 4 · Core quality (`DIAG_PRINC` & `IDENT` non-blank) | {final_v} | {s4_rej} | `{after_d} - {s4_rej} = {final_v}` |
| **Target Municipality Rejected (`Stages 2 + 3 + 4`)** | — | **{target_rej}** | `{after_m} - {final_v} = {target_rej}` |
| **All-Stage Unique Rejected Records (`Stages 1..4`)** | — | **{uniq_rej}** | `{raw_rows} - {final_v} = {uniq_rej}` |

- **Records failing multiple rules simultaneously:** `{multi_total}` overall (`{multi_target}` within target municipality).
- **Date Audit Diagnostics:** missing/unparseable overall=`{date_diag.get('all_missing_or_unparseable', 0)}` (target=`{date_diag.get('target_missing_or_unparseable', 0)}`), `DT_SAIDA < DT_INTER` overall=`{date_diag.get('all_discharge_before_admission', 0)}` (target=`{date_diag.get('target_discharge_before_admission', 0)}`).

### Exclusion Categories (A–E Traceability)

| Category | Count | Scope Note |
| --- | ---: | --- |
| A. Geographic exclusions (`STAGE_1_GEOGRAPHY`) | {excl_cat.get('A_geography', s1_rej)} | Outside target `MUNIC_RES` |
| B. Age exclusions (`STAGE_2_AGE`) | {excl_cat.get('B_age', s2_rej)} | Within target `MUNIC_RES`, outside 0–17 |
| C. Temporal date rejections (`STAGE_3_DATES`) | {excl_cat.get('C_dates', s3_rej)} | Missing dates or `DT_SAIDA < DT_INTER` |
| D. Data integrity / quality rejections (`STAGE_4_QUALITY`) | {excl_cat.get('D_data_integrity_quality', s4_rej)} | Missing/blank core `DIAG_PRINC` or `IDENT` |
| E. Other methodological rejections | {excl_cat.get('E_other_methodological', 0)} | None applied in pilot |

### Rejection Events by Quality Rule (Event Counts vs. Unique Rejected Records)

| Quality Rule | All-Record Rule Events | Target-Municipality Rule Events |
| --- | ---: | ---: |
{rules_rows}

## 2. Observed Columns in Source File

{cols_md}

## 3. Automated Validation Checks

| Check | Status | Detail |
| --- | --- | --- |
{checks_rows}

### Blocking Errors
{errors_md}

### Non-Blocking Warnings
{warnings_md}

## 4. Output Locations
```json
{json.dumps(execution_event.get('output_locations', {}), indent=2, ensure_ascii=False)}
```

## 5. Epidemiological Expansion & Length of Stay (`DIAS_PERM`)

- **Total Accepted AIHs (`unique N_AIH`):** `{ep_rec.get('total_accepted_aihs', final_v)}`
- **Chapter V (`F00–F99`) Principal Diagnosis:** `{ep_rec.get('principal_chapter_v_aihs', 0)}`
- **AIHs with Secondary Chapter V Diagnoses (non-primary):** `{ep_rec.get('secondary_chapter_v_aihs', 0)}`
- **Any Chapter V (deduplicated union):** `{ep_rec.get('any_chapter_v_unique_aihs', 0)}`
- **Self-Inflicted Injury (`X60–X84`) Independent Dimension:** `{ep_rec.get('self_harm_x60_x84_aihs', 0)}` *(overlap with primary Cap. V = `{ep_rec.get('overlap_x60_x84_and_principal_chapv', 0)}`)*
- **Valid `DIAS_PERM` Records:** `{ep_rec.get('valid_los_aihs', 0)}` / `{ep_rec.get('total_accepted_aihs', final_v)}` (`reconciliation_consistent = {ep_rec.get('reconciliation_consistent', True)}`)

| Chapter V Subgroup | AIHs | Valid LOS (`n`) | Total Days | Mean Days | Median Days | Min–Max |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
{los_rows}
"""
    report_path.write_text(content, encoding="utf-8", newline="\n")
    return report_path


def run_pilot_extraction(
    dbc_path: Path,
    competency: str,
    mode: str = MODE_MANUAL,
    config_path: Path = Path("config/project_config.yaml"),
    output_formats: Iterable[str] = ("csv", "parquet"),
    verify_decompress: bool = True,
    report_path: Optional[Path] = None,
    dashboard_paths: Optional[Iterable[Path]] = None,
    prevent_duplicate: bool = False,
    skip_raw_export: bool = False,
    rejected_format: str = "csv",
) -> Dict[str, object]:
    """Execute end-to-end pilot extraction, reconciliation, validation, manifest, report, and logs."""
    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    processed_dir = Path(acq_cfg.get("processed_dir", "data/processed"))
    validated_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
    logs_dir = Path(acq_cfg.get("logs_dir", "logs"))
    default_uf = str(acq_cfg.get("default_uf", "MG")).upper()

    exec_id = f"exec-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:6]}"
    src_dbc = Path(dbc_path)
    comp_meta = _load_companion_meta(src_dbc, default_uf=default_uf)

    manifest_path = write_execution_manifest(
        logs_dir,
        exec_id,
        {
            "execution_id": exec_id,
            "started_at": _utc_now_iso(),
            "status": "RUNNING",
            "pipeline_version": PIPELINE_VERSION,
            "rules_version": RULES_VERSION,
            "uf": comp_meta["uf"],
            "competency": competency,
            "source_file": str(src_dbc),
            "source_url": comp_meta["source_url"],
            "extraction_mode": mode,
        },
    )

    try:
        integrity = validate_dbc_file(src_dbc, verify_decompress=verify_decompress)
        if not integrity.valid:
            fail_event = {
                "execution_id": exec_id,
                "timestamp": _utc_now_iso(),
                "pipeline_version": PIPELINE_VERSION,
                "rules_version": RULES_VERSION,
                "uf": comp_meta["uf"],
                "source_file": str(src_dbc),
                "source_url": comp_meta["source_url"],
                "source_sha256": integrity.sha256,
                "competency": competency,
                "extraction_mode": mode,
                "records_read": 0,
                "records_processed": 0,
                "validation_status": "FAILED",
                "output_locations": {},
                "manifest_path": str(manifest_path),
                "errors": [integrity.error or "Invalid DBC integrity."],
                "warnings": [],
            }
            record_execution_event(logs_dir, fail_event)
            write_execution_manifest(logs_dir, exec_id, {**fail_event, "status": "FAILED"})
            raise ValueError(integrity.error)

        prior_run = find_duplicate_execution(logs_dir, integrity.sha256, competency, PIPELINE_VERSION)
        if prior_run is not None and prevent_duplicate:
            raise RuntimeError(
                f"Duplicate execution blocked: matches completed run {prior_run.get('execution_id')} "
                f"for sha256={integrity.sha256[:12]} and competency={competency}."
            )

        raw_df = read_dbc_to_dataframe(src_dbc)
        raw_exports = (
            {}
            if skip_raw_export
            else export_dataframe(raw_df, processed_dir, f"{src_dbc.stem}_raw", formats=output_formats)
        )

        munic_code = cfg.get("scope", {}).get("municipality_ibge_code")
        prefixes = {k: v["prefixes"] for k, v in cfg.get("icd10_target_groups", {}).items()}
        clean_df, rejected_df, audit = transform_with_rejected(
            raw_df,
            munic_res_code=munic_code,
            group_prefixes=prefixes,
        )

        val_report = validate_admissions_dataset(clean_df, munic_res_code=munic_code)
        warnings = list(val_report.warnings)
        if prior_run is not None:
            warnings.append(
                f"Duplicate execution reprocessed identical input previously completed by {prior_run.get('execution_id')}."
            )

        val_exports = export_dataframe(clean_df, validated_dir, f"{src_dbc.stem}_validated", formats=output_formats)
        epidemio_analytics = compute_epidemiological_expansion(clean_df)

        output_locations: Dict[str, object] = {
            "raw_converted": raw_exports,
            "validated": val_exports,
        }
        if not rejected_df.empty:
            rej_exports = export_dataframe(
                rejected_df, validated_dir, f"{src_dbc.stem}_rejected", formats=(rejected_format,)
            )
            output_locations["rejected"] = rej_exports

        event: Dict[str, object] = {
            "execution_id": exec_id,
            "timestamp": _utc_now_iso(),
            "pipeline_version": PIPELINE_VERSION,
            "rules_version": RULES_VERSION,
            "uf": comp_meta["uf"],
            "source_file": str(src_dbc),
            "source_url": comp_meta["source_url"],
            "size_bytes": int(integrity.size_bytes),
            "source_sha256": integrity.sha256,
            "decompression_ok": True,
            "competency": competency,
            "extraction_mode": mode,
            "records_read": int(len(raw_df)),
            "records_processed": int(len(clean_df)),
            "reconciliation": audit,
            "epidemiological_summary": epidemio_analytics.get("reconciliation", {}),
            "validation_status": val_report.status,
            "validation_summary": {
                "total_checks": len(val_report.checks),
                "passed_checks": sum(1 for c in val_report.checks if c["status"] == "PASS"),
                "warn_checks": sum(1 for c in val_report.checks if c["status"] == "WARN"),
                "error_checks": sum(1 for c in val_report.checks if c["status"] == "ERROR"),
            },
            "output_locations": output_locations,
            "manifest_path": str(manifest_path),
            "errors": list(val_report.errors),
            "warnings": warnings,
        }
        if report_path is not None:
            resolved_report_path = Path(report_path)
        elif mode != MODE_FULL_EXTRACTION and str(competency) == "2024-01":
            resolved_report_path = Path("docs/pilot_extraction_report.md")
        else:
            # DOC_TRUTH_BARRIER: preserve homologated 2024-01 pilot report untouched during Mode 3 / other months
            resolved_report_path = Path("docs/reports/latest_extraction_report.md")
        generated_report = _write_pilot_report(
            resolved_report_path,
            event,
            audit,
            val_report.to_dict(),
            list(raw_df.columns),
            epidemio_analytics=epidemio_analytics,
        )
        event["output_locations"]["pilot_report"] = str(generated_report)
        record_execution_event(logs_dir, event)
        write_execution_manifest(
            logs_dir,
            exec_id,
            {**event, "status": "COMPLETED", "completed_at": _utc_now_iso()},
        )

        dashboard_sync_result: Optional[Dict[str, object]] = None
        if dashboard_paths is not None:
            dashboard_sync_result = sync_dashboard_from_latest(
                config_path=config_path,
                logs_dir=logs_dir,
                html_paths=dashboard_paths,
                event=event,
                audit=audit,
                validated_df=clean_df,
            )

        val_dict = val_report.to_dict()
        val_dict["warnings"] = warnings
        result: Dict[str, object] = {
            "execution": event,
            "audit": audit,
            "validation": val_dict,
            "columns_found": list(raw_df.columns),
        }
        if dashboard_sync_result is not None:
            result["dashboard_sync"] = dashboard_sync_result["updated_files"]
        return result
    except Exception as exc:
        if manifest_path.exists():
            try:
                cur = json.loads(manifest_path.read_text(encoding="utf-8"))
                if cur.get("status") == "RUNNING":
                    cur["status"] = "FAILED"
                    cur["failed_at"] = _utc_now_iso()
                    cur["error"] = str(exc)
                    write_execution_manifest(logs_dir, exec_id, cur)
            except (OSError, json.JSONDecodeError):
                pass
        raise


def import_and_run_manual(
    local_file: Path,
    competency: str = "unknown",
    config_path: Path = Path("config/project_config.yaml"),
    output_formats: Iterable[str] = ("csv", "parquet"),
) -> Dict[str, object]:
    """Mode 1 helper: import a local DBC into data/raw/sihsus/ and run pilot extraction."""
    cfg = load_config(Path(config_path))
    raw_dir = Path(cfg.get("acquisition", {}).get("raw_dir", "data/raw/sihsus"))
    import_info = import_manual_dbc(local_file, raw_dir, source_origin="manual_local", competency=competency)
    pipeline_info = run_pilot_extraction(
        Path(import_info["imported_path"]),
        competency=competency,
        mode=MODE_MANUAL,
        config_path=config_path,
        output_formats=output_formats,
    )
    return {"import": import_info, **pipeline_info}


def _write_historical_report(
    report_path: Path,
    historical: Dict[str, object],
    warehouse_summary: Optional[Dict[str, object]] = None,
) -> Path:
    """Generate docs/historical_2015_2025_report.md with 11-year reconciliation & highlights."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    uf = str(historical["uf"])
    start_year = int(historical["start_year"])
    end_year = int(historical["end_year"])
    rec = historical["reconciliation_historical"]  # type: ignore[index]
    hl = historical["highlights_historical"]  # type: ignore[index]
    ep_h = historical["epidemiological_historical"]  # type: ignore[index]
    yearly = historical["yearly_series"]  # type: ignore[index]
    fact = ep_h.get("factorial_profile") or {}  # type: ignore[union-attr]
    plaus = ep_h.get("clinical_plausibility") or {}  # type: ignore[union-attr]
    sens = plaus.get("sensitivity_summary") or {}
    surv = ep_h.get("secondary_surveillance") or {}  # type: ignore[union-attr]
    xh = ep_h.get("self_harm_x60_x84") or {}  # type: ignore[union-attr]

    y_rows = []
    for y in yearly:
        mcv = f"{y['mean_los_cap_v']:.2f}" if y.get("mean_los_cap_v") is not None else "N/A"
        mall = f"{y['mean_los_all']:.2f}" if y.get("mean_los_all") is not None else "N/A"
        y_rows.append(
            f"| `{y['year']}` | {y['months_validated']}/12 (`{y['status']}`) | {y['raw_rows']:,} | "
            f"{y['after_munic_res']:,} | {y['accepted_aihs']:,} | {y['chapter_v_aihs']:,} ({y['chapter_v_share_pct']:.2f}%) | "
            f"{y['depressive_episodes']:,} | {y['self_harm_x60_x84']:,} | {mcv} | {mall} |"
        )

    phase_rows = "\n".join(
        f"| {p['labelEn']} | {p['yearsCount']} | {p['accepted_aihs']:,} | {p['chapter_v_aihs']:,} | {p['mean_annual_cap_v']} | {p['chapter_v_share_pct']:.2f}% |"
        for p in (hl.get("pandemic_period_comparison") or [])
    )

    pm_cv = hl.get("peak_month_chapter_v") or {}
    py_cv = hl.get("peak_year_chapter_v") or {}
    dom_cv = hl.get("dominant_age_group_chapter_v") or {}
    ov_top = (hl.get("overall_chapter_v_ranking") or {}).get("top_category") or {}
    sx_cv = (fact.get("sex_distribution") or {}).get("chapter_v") or {}
    cu_cv = (fact.get("care_urgency") or {}).get("chapter_v") or {}
    tf_cv = (fact.get("territorial_flow") or {}).get("chapter_v") or {}

    wh_note = (
        f"- **SQLite Warehouse Reconciled (`SQL == Python`):** `{warehouse_summary.get('sql_vs_python_reconciled')}` (`{warehouse_summary.get('db_path')}`)"
        if warehouse_summary
        else "- **SQLite Warehouse:** Pending rebuild"
    )

    content = f"""# Historical Multi-Year SIH/SUS Extraction Report ({uf} · {start_year}–{end_year})

- **Scope:** `{uf}` residents in Montes Claros (`MUNIC_RES = 314330`), ages `0–17`, hospital inpatient AIHs only.
- **Monthly Competencies Validated:** `{historical['months_validated']}/{historical['months_expected']}` (`full_series_complete = {historical['full_series_complete']}`)
- **Engine:** `historical_analytics v{HISTORICAL_ANALYTICS_VERSION}`
{wh_note}

## 1. Year-by-Year Consolidated Table ({start_year}–{end_year})

| Year | Months | Raw {uf} AIHs | MOC `314330` | Accepted `0–17` | Cap. V (`F00–F99`) | `F32–F33` | `X60–X84` | Cap. V Mean LOS | All `0–17` Mean LOS |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(y_rows)}

## 2. Cumulative Mathematical Reconciliation ({start_year}–{end_year})

- **Raw {uf} AIHs Read:** `{rec['raw_rows']:,}`
- **Montes Claros (`MUNIC_RES = 314330`):** `{rec['after_munic_res']:,}` (Geographic exclusions: `{rec['rejected_stage_1_geography']:,}`)
- **Accepted Pediatric AIHs (`0–17`):** `{rec['final_validated']:,}` (Unique `N_AIH` across series: `{rec['unique_n_aih_across_series']:,}`, cross-month repeats: `{rec['cross_month_repeated_n_aih_count']:,}`)
- **Stage 2/3/4 Target Rejections:** `{rec['rejected_target_municipality']:,}` · **All-Stage Unique Rejected:** `{rec['unique_rejected_records']:,}` · **Reconciled:** `{rec['reconciliation_balanced']}`

## 3. Historical Highlights, Factorial Profile & Methodological Guardrails

- **Peak Year (Chapter V):** `{py_cv.get('year', 'N/A')}` (`{py_cv.get('chapter_v_aihs', 0):,}` Cap. V AIHs)
- **Peak Month (Chapter V across {start_year}–{end_year}):** `{pm_cv.get('competency', 'N/A')}` (`{pm_cv.get('chapter_v_aihs', 0)}` Cap. V AIHs)
- **Dominant Age Group (Cap. V):** `{dom_cv.get('ageEn', 'N/A')}` (`{dom_cv.get('count', 0):,}` AIHs, `{dom_cv.get('pct', 0)}%`)
- **Top 3-Char Chapter V Category Overall:** `{ov_top.get('code', 'N/A')}` — *{ov_top.get('descEn', 'N/A')}* (`{ov_top.get('count', 0):,}` AIHs, `{ov_top.get('pct', 0)}%`)
- **Clinical-Age Plausibility Sensitivity:** Raw Cap. V `{sens.get('chapter_v_raw', 0):,}` vs. Plausible `{sens.get('chapter_v_plausible_only', 0):,}` (`{plaus.get('anomaly_count', 0)}` HIGH anomalies, `{plaus.get('review_required_count', 0)}` REVIEW flags preserved without deletion)
- **Secondary Surveillance (Separate Dimensions):** `X60–X84` = `{xh.get('total_self_harm_aihs', 0):,}` · `Y10–Y34` = `{(surv.get('undetermined_intent_y10_y34') or {}).get('total_aihs', 0):,}` · `T36–T50` = `{(surv.get('drug_poisoning_t36_t50') or {}).get('total_aihs', 0):,}`
- **Factorial Care Profile (Chapter V):** Female share `{sx_cv.get('female_pct', 0)}%` · Urgency admissions (`CAR_INT=02`) `{cu_cv.get('urgency_pct', 0)}%` · In-municipality retention (`MUNIC_MOV=314330`) `{tf_cv.get('in_munic_pct', 0)}%`

## 4. Descriptive Period Comparison (Pre-Pandemic vs. Pandemic vs. Post-Pandemic)

> **Non-Causal Note:** Descriptive averages summarize inpatient AIH volume across SIH/SUS billing competencies and do not establish causal effects or community-level prevalence.

| Period | Years | Accepted `0–17` | Cap. V AIHs | Mean Annual Cap. V | Cap. V Share |
| :--- | ---: | ---: | ---: | ---: | ---: |
{phase_rows}
"""
    report_path.write_text(content, encoding="utf-8", newline="\n")
    return report_path


def run_full_extraction(
    config_path: Path = Path("config/project_config.yaml"),
    confirm_authorized: bool = False,
    confirmation_phrase: str = "",
    uf: Optional[str] = None,
    start_year: Optional[int] = None,
    end_year: Optional[int] = None,
    download_missing: bool = True,
    force_reprocess: bool = False,
    build_warehouse: bool = True,
    sync_dashboard: bool = True,
    max_retries: int = 3,
    ftp_factory: Callable[..., ftplib.FTP] = ftplib.FTP,
) -> Dict[str, object]:
    """Mode 3: Controlled resumable multi-year (2015–2025) SIH/SUS extraction & consolidation."""
    import pandas as pd

    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    scope_cfg = cfg.get("scope", {})

    if not acq_cfg.get("pilot_approved", False) or not acq_cfg.get("full_extraction_enabled", False):
        raise PermissionError(
            "MODE 3 (FULL_EXTRACTION) is DISABLED until the pilot extraction is validated and approved."
        )
    if not confirm_authorized or confirmation_phrase != FULL_EXTRACTION_CONFIRM_PHRASE:
        raise PermissionError(
            "MODE 3 requires explicit CLI/Python confirmation "
            f"(confirm_authorized=True and confirmation_phrase='{FULL_EXTRACTION_CONFIRM_PHRASE}')."
        )

    target_uf = str(uf or acq_cfg.get("default_uf", "MG")).strip().upper()
    s_year = int(start_year or scope_cfg.get("period_start_year", 2015))
    e_year = int(end_year or scope_cfg.get("period_end_year", 2025))
    if s_year > e_year:
        raise ValueError(f"Invalid year range: {s_year} > {e_year}")

    raw_dir = Path(acq_cfg.get("raw_dir", "data/raw/sihsus"))
    validated_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
    logs_dir = Path(acq_cfg.get("logs_dir", "logs"))
    ftp_host = str(acq_cfg.get("official_ftp_host", DEFAULT_FTP_HOST))
    ftp_dir = str(acq_cfg.get("official_ftp_dir", DEFAULT_FTP_DIR))

    from acquisition.services.file_manager import read_execution_history

    existing_history = read_execution_history(logs_dir)
    passing_comps = {
        str(e.get("competency")): e
        for e in reversed(existing_history)
        if str(e.get("validation_status", "")) in {"PASSED", "PASSED_WITH_WARNINGS"}
        and str(e.get("uf", target_uf)).upper() == target_uf
    }

    per_month: List[Dict[str, object]] = []
    errors: List[Dict[str, str]] = []

    for yr in range(s_year, e_year + 1):
        for mo in range(1, 13):
            comp = f"{yr:04d}-{mo:02d}"
            filename = build_rd_filename(target_uf, yr, mo)
            dbc_path = raw_dir / filename

            if not dbc_path.exists() and download_missing:
                last_exc: Optional[Exception] = None
                for attempt in range(1, max(1, max_retries) + 1):
                    try:
                        dl_info = download_pilot_competency(
                            target_uf,
                            yr,
                            mo,
                            raw_dir=raw_dir,
                            host=ftp_host,
                            directory=ftp_dir,
                            ftp_factory=ftp_factory,
                        )
                        dbc_path = Path(str(dl_info["file_path"]))
                        last_exc = None
                        break
                    except Exception as exc:
                        last_exc = exc
                        if attempt < max_retries:
                            time.sleep(min(2 * attempt, 5))
                if last_exc is not None:
                    errors.append({"competency": comp, "stage": "download", "error": str(last_exc)})
                    per_month.append({"competency": comp, "file": filename, "action": "download_failed", "error": str(last_exc)})
                    continue

            if not dbc_path.exists():
                per_month.append({"competency": comp, "file": filename, "action": "missing_pending"})
                continue

            val_pq = validated_dir / f"{dbc_path.stem}_validated.parquet"
            val_csv = validated_dir / f"{dbc_path.stem}_validated.csv"
            already_ok = (comp in passing_comps) and (val_pq.exists() or val_csv.exists())

            if force_reprocess or not already_ok:
                try:
                    res = run_pilot_extraction(
                        dbc_path,
                        competency=comp,
                        mode=MODE_FULL_EXTRACTION,
                        config_path=config_path,
                        output_formats=("parquet",),
                        dashboard_paths=None,
                        prevent_duplicate=False,
                        skip_raw_export=True,
                        rejected_format="parquet",
                    )
                    per_month.append(
                        {
                            "competency": comp,
                            "file": dbc_path.name,
                            "action": "processed",
                            "execution_id": res["execution"]["execution_id"],
                            "records_processed": res["execution"]["records_processed"],
                            "status": res["validation"]["status"],
                        }
                    )
                except Exception as exc:
                    errors.append({"competency": comp, "stage": "etl", "error": str(exc)})
                    per_month.append({"competency": comp, "file": dbc_path.name, "action": "etl_failed", "error": str(exc)})
            else:
                per_month.append(
                    {
                        "competency": comp,
                        "file": dbc_path.name,
                        "action": "reused_validated",
                        "execution_id": passing_comps[comp].get("execution_id"),
                        "records_processed": passing_comps[comp].get("records_processed"),
                        "status": passing_comps[comp].get("validation_status"),
                    }
                )

    # Consolidate historical validated Parquet across all validated months in [s_year..e_year]
    frames: List[pd.DataFrame] = []
    validated_comps: List[str] = []
    for yr in range(s_year, e_year + 1):
        for mo in range(1, 13):
            comp = f"{yr:04d}-{mo:02d}"
            stem = build_rd_filename(target_uf, yr, mo).replace(".dbc", "")
            pq_p = validated_dir / f"{stem}_validated.parquet"
            csv_p = validated_dir / f"{stem}_validated.csv"
            if pq_p.exists():
                df_m = pd.read_parquet(pq_p)
                df_m["COMPETENCIA"] = comp
                frames.append(df_m)
                validated_comps.append(comp)
            elif csv_p.exists():
                df_m = pd.read_csv(csv_p, dtype=str, low_memory=False)
                df_m["COMPETENCIA"] = comp
                frames.append(df_m)
                validated_comps.append(comp)

    consolidated_df = pd.concat(frames, ignore_index=True) if frames else pd.DataFrame()
    historical_outputs: Dict[str, str] = {}
    if len(consolidated_df) > 0:
        historical_outputs = export_dataframe(
            consolidated_df,
            validated_dir,
            f"RD{target_uf}_{s_year}_{e_year}_validated",
            formats=("parquet",),
        )

    historical = load_historical_analytics_from_disk(
        start_year=s_year,
        end_year=e_year,
        uf=target_uf,
        logs_dir=logs_dir,
        validated_dir=validated_dir,
        raw_dir=raw_dir,
    )

    warehouse_summary: Optional[Dict[str, object]] = None
    if build_warehouse and len(consolidated_df) > 0:
        db_target = Path(acq_cfg.get("warehouse_db", "data/warehouse/sihsus_analytics.db"))
        exp_target = Path(acq_cfg.get("powerbi_export_dir", "data/warehouse/powerbi_export"))
        warehouse_summary = build_sql_warehouse(
            consolidated_df,
            db_path=db_target,
            export_dir=exp_target,
            validated_competencies=validated_comps,
            raw_dir=raw_dir,
        )
        (logs_dir / "warehouse_summary.json").write_text(
            json.dumps(warehouse_summary, indent=2, ensure_ascii=False), encoding="utf-8"
        )

    plaus_audit_info: Optional[Dict[str, object]] = None
    if len(consolidated_df) > 0:
        plaus_audit_info = export_plausibility_audit_artifacts(
            consolidated_df,
            local_csv_path=validated_dir / f"RD{target_uf}_{s_year}_{e_year}_plausibility_audit.csv",
            public_md_path=Path(f"docs/clinical_plausibility_audit_{s_year}_{e_year}.md"),
            raw_dir=raw_dir,
        )

    hist_report_path = _write_historical_report(
        Path(f"docs/historical_{s_year}_{e_year}_report.md"),
        historical,
        warehouse_summary=warehouse_summary,
    )

    build_coverage_matrix(
        config_path=config_path,
        uf=target_uf,
        check_remote=False,
        write_artifacts=True,
        ftp_factory=ftp_factory,
    )

    synced_files: List[str] = []
    if sync_dashboard:
        sync_res = sync_dashboard_from_latest(
            config_path=config_path,
            logs_dir=logs_dir,
            html_paths=(Path("index.html"),),
        )
        synced_files = list(sync_res.get("updated_files", []))

    return {
        "uf": target_uf,
        "start_year": s_year,
        "end_year": e_year,
        "months_processed_or_reused": len(validated_comps),
        "errors": errors,
        "per_month": per_month,
        "historical_outputs": historical_outputs,
        "historical_report_path": str(hist_report_path),
        "plausibility_audit": plaus_audit_info,
        "warehouse_summary": warehouse_summary,
        "dashboard_sync": synced_files,
        "reconciliation_historical": historical["reconciliation_historical"],
    }


def _write_annual_report(
    report_path: Path,
    annual: Dict[str, object],
) -> Path:
    """Generate docs/annual_<year>_report.md with 12-month series and highlights."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    year = int(annual["year"])
    uf = str(annual["uf"])
    rec = annual["reconciliation_annual"]  # type: ignore[index]
    hl = annual["highlights"]  # type: ignore[index]
    series = annual["monthly_series"]  # type: ignore[index]
    ep_a = annual["epidemiological_annual"]  # type: ignore[index]
    cv_a = ep_a["chapter_v_by_age"]

    month_rows = []
    for m in series:
        mlos_cv = f"{m['mean_los_cap_v']:.2f}" if m.get("mean_los_cap_v") is not None else "N/A"
        mlos_all = f"{m['mean_los_all']:.2f}" if m.get("mean_los_all") is not None else "N/A"
        month_rows.append(
            f"| `{m['competency']}` ({m['shortPt']}) | `{m['status']}` | {m['raw_rows']:,} | "
            f"{m['after_munic_res']:,} | {m['accepted_aihs']:,} | {m['chapter_v_aihs']:,} | "
            f"{m['depressive_episodes']:,} | {mlos_cv} | {mlos_all} |"
        )

    pm_cv = hl.get("peak_month_chapter_v") or {}
    pm_all = hl.get("peak_month_all_pediatric") or {}
    dom_cv = hl.get("dominant_age_group_chapter_v") or {}
    dom_all = hl.get("dominant_age_group_all_pediatric") or {}
    dom_rank = hl.get("top_in_dominant_age_group_chapter_v") or {}
    dom_top_cat = dom_rank.get("top_category") or {}
    dom_top_code = dom_rank.get("top_code") or {}
    ov_rank = hl.get("overall_chapter_v_ranking") or {}
    ov_top_cat = ov_rank.get("top_category") or {}
    ov_top_code = ov_rank.get("top_code") or {}

    code_lines = []
    for c in ov_rank.get("categories_3char", [])[:15]:
        code_lines.append(
            f"| `{c['code']}` | {c['descPt']} ({c['descEn']}) | {c['count']:,} | {c['pct']:.1f}% |"
        )

    content = f"""# Annual Cohort Extraction Report — {uf} / {year} (12-Month Controlled Pilot)

- **Reference Scope:** `{uf} / {year}` (`{annual['months_validated']}/{annual['months_expected']}` monthly competencies validated)
- **Full Year Complete:** `{annual['coverage_complete_for_year']}` (Mode 3 2015–2025 remains **LOCKED**)
- **Analytics Engine:** `annual_analytics v{ANNUAL_ANALYTICS_VERSION}`

## 1. Month-by-Month Consolidated Table (`{year}-01` .. `{year}-12`)

| Competency | Status | Raw MG AIHs | MOC `314330` | Accepted `0–17` | Cap. V (`F00–F99`) | `F32–F33` | Cap. V Mean LOS | All `0–17` Mean LOS |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
{chr(10).join(month_rows)}

## 2. Annual Reconciliation Totals (`{year}`)

- **Raw MG AIHs Read:** `{rec['raw_rows']:,}`
- **Montes Claros (`MUNIC_RES = 314330`):** `{rec['after_munic_res']:,}` (Excluded geography: `{rec['rejected_stage_1_geography']:,}`)
- **Accepted Pediatric AIHs (`0–17`):** `{rec['final_validated']:,}` (Unique `N_AIH` across months: `{rec['unique_n_aih_across_months']:,}`, cross-month repeated `N_AIH`: `{rec['cross_month_repeated_n_aih_count']:,}`)
- **Target MOC Rejected:** `{rec['rejected_target_municipality']:,}` · **All-Stage Rejected:** `{rec['unique_rejected_records']:,}` · **Reconciled:** `{rec['reconciliation_balanced']}`
- **Total Chapter V (`F00–F99` Primary):** `{cv_a['total_chapter_v_primary_aihs']:,}`

## 3. Epidemiological Prevalence Highlights (`{year}`)

1. **Peak Month (Chapter V `F00–F99`):** `{pm_cv.get('competency', 'N/A')}` ({pm_cv.get('fullPt', '')}) — `{pm_cv.get('chapter_v_aihs', 0)}` AIHs (`{pm_cv.get('pct_of_annual_capv', 0)}%` of annual Cap. V; ties: `{pm_cv.get('tied_months', [])}`)
2. **Peak Month (All Pediatric `0–17`):** `{pm_all.get('competency', 'N/A')}` — `{pm_all.get('accepted_aihs', 0)}` AIHs (`{pm_all.get('pct_of_annual_accepted', 0)}%`)
3. **Dominant Age Group (Chapter V):** `{dom_cv.get('agePt', 'N/A')}` (`{dom_cv.get('ageEn', 'N/A')}`) — `{dom_cv.get('count', 0)}` AIHs (`{dom_cv.get('pct', 0)}%` of Cap. V; All `0–17` dominant: `{dom_all.get('agePt', 'N/A')}` with `{dom_all.get('count', 0)}`)
4. **Top Pathology in Dominant Cap. V Age Group (`{dom_cv.get('agePt', 'N/A')}`):** Category `{dom_top_cat.get('code', 'N/A')}` (*{dom_top_cat.get('descPt', 'N/A')}*, `{dom_top_cat.get('count', 0)}` AIHs / `{dom_top_cat.get('pct', 0)}%`); Specific ICD-10 `{dom_top_code.get('code', 'N/A')}` (*{dom_top_code.get('descPt', 'N/A')}*, `{dom_top_code.get('count', 0)}` AIHs / `{dom_top_code.get('pct', 0)}%`)
5. **Top Pathology Overall (Annual Chapter V Closing):** Category `{ov_top_cat.get('code', 'N/A')}` (*{ov_top_cat.get('descPt', 'N/A')}*, `{ov_top_cat.get('count', 0)}` AIHs / `{ov_top_cat.get('pct', 0)}%`); Specific ICD-10 `{ov_top_code.get('code', 'N/A')}` (*{ov_top_code.get('descPt', 'N/A')}*, `{ov_top_code.get('count', 0)}` AIHs / `{ov_top_code.get('pct', 0)}%`)

## 4. Chapter V 3-Character Category Ranking (`DIAG_PRINC`, `{year}`)

| ICD-10 | Description | AIHs | Share of Cap. V |
| :--- | :--- | ---: | ---: |
{chr(10).join(code_lines) if code_lines else "| `—` | No Chapter V records validated yet | 0 | 0.0% |"}
"""
    report_path.write_text(content, encoding="utf-8", newline="\n")
    return report_path


def run_annual_cohort_extraction(
    uf: Optional[str] = None,
    year: Optional[int] = None,
    months: Optional[Iterable[int]] = None,
    download_missing: bool = False,
    force_reprocess: bool = False,
    config_path: Path = Path("config/project_config.yaml"),
    output_formats: Iterable[str] = ("csv", "parquet"),
    dashboard_paths: Optional[Iterable[Path]] = (Path("index.html"),),
    ftp_factory: Callable[..., ftplib.FTP] = ftplib.FTP,
) -> Dict[str, object]:
    """Controlled 12-month single-year acquisition, ETL, reconciliation, and reporting.

    Operates strictly on ONE authorized reference year (1..12 months) and never
    unlocks Mode 3 multi-year extraction (2015–2025).
    """
    import pandas as pd

    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    target_uf = str(uf or acq_cfg.get("annual_pilot_uf") or acq_cfg.get("default_uf", "MG")).strip().upper()
    target_year = int(year or acq_cfg.get("annual_pilot_year", 2024))
    raw_dir = Path(acq_cfg.get("raw_dir", "data/raw/sihsus"))
    validated_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
    logs_dir = Path(acq_cfg.get("logs_dir", "logs"))
    ftp_host = str(acq_cfg.get("official_ftp_host", DEFAULT_FTP_HOST))
    ftp_dir = str(acq_cfg.get("official_ftp_dir", DEFAULT_FTP_DIR))

    month_list = [int(m) for m in (months or acq_cfg.get("annual_pilot_months", list(range(1, 13))))]
    if len(month_list) > 12 or any(m < 1 or m > 12 for m in month_list):
        raise ValueError("Controlled annual cohort permits at most months 1..12 of a single year.")

    from acquisition.services.file_manager import read_execution_history

    existing_history = read_execution_history(logs_dir)
    passing_comps = {
        str(e.get("competency")): e
        for e in reversed(existing_history)
        if str(e.get("validation_status", "")) in {"PASSED", "PASSED_WITH_WARNINGS"}
        and str(e.get("uf", target_uf)).upper() == target_uf
    }

    per_month_status: List[Dict[str, object]] = []
    for m in month_list:
        comp = f"{target_year:04d}-{m:02d}"
        filename = build_rd_filename(target_uf, target_year, m)
        dbc_path = raw_dir / filename
        downloaded_info = None
        if not dbc_path.exists() and download_missing:
            downloaded_info = download_pilot_competency(
                target_uf,
                target_year,
                m,
                raw_dir=raw_dir,
                host=ftp_host,
                directory=ftp_dir,
                ftp_factory=ftp_factory,
            )
            dbc_path = Path(str(downloaded_info["file_path"]))

        if not dbc_path.exists():
            per_month_status.append({"competency": comp, "file": filename, "action": "missing_pending"})
            continue

        val_pq = validated_dir / f"{dbc_path.stem}_validated.parquet"
        val_csv = validated_dir / f"{dbc_path.stem}_validated.csv"
        already_ok = (comp in passing_comps) and (val_pq.exists() or val_csv.exists())
        if force_reprocess or not already_ok:
            res = run_pilot_extraction(
                dbc_path,
                competency=comp,
                mode=MODE_PILOT_DOWNLOAD,
                config_path=config_path,
                output_formats=output_formats,
                dashboard_paths=None,
                prevent_duplicate=False,
            )
            per_month_status.append(
                {
                    "competency": comp,
                    "file": dbc_path.name,
                    "action": "processed",
                    "execution_id": res["execution"]["execution_id"],
                    "records_processed": res["execution"]["records_processed"],
                    "status": res["validation"]["status"],
                }
            )
        else:
            per_month_status.append(
                {
                    "competency": comp,
                    "file": dbc_path.name,
                    "action": "reused_validated",
                    "execution_id": passing_comps[comp].get("execution_id"),
                    "records_processed": passing_comps[comp].get("records_processed"),
                    "status": passing_comps[comp].get("validation_status"),
                }
            )

    annual = load_annual_analytics_from_disk(
        year=target_year,
        uf=target_uf,
        logs_dir=logs_dir,
        validated_dir=validated_dir,
    )

    # Save consolidated annual dataset from verified monthly outputs without touching raw files
    frames = []
    for m in month_list:
        stem = build_rd_filename(target_uf, target_year, m).replace(".dbc", "")
        pq_p = validated_dir / f"{stem}_validated.parquet"
        csv_p = validated_dir / f"{stem}_validated.csv"
        if pq_p.exists():
            df_m = pd.read_parquet(pq_p)
            df_m["COMPETENCIA"] = f"{target_year:04d}-{m:02d}"
            frames.append(df_m)
        elif csv_p.exists():
            df_m = pd.read_csv(csv_p, dtype=str, low_memory=False)
            df_m["COMPETENCIA"] = f"{target_year:04d}-{m:02d}"
            frames.append(df_m)

    annual_outputs: Dict[str, str] = {}
    if frames:
        annual_df = pd.concat(frames, ignore_index=True)
        annual_outputs = export_dataframe(
            annual_df,
            validated_dir,
            f"RD{target_uf}{target_year}_annual_validated",
            formats=output_formats,
        )

    annual_report_path = _write_annual_report(Path(f"docs/annual_{target_year}_report.md"), annual)

    synced_files: List[str] = []
    if dashboard_paths:
        sync_res = sync_dashboard_from_latest(
            config_path=config_path,
            logs_dir=logs_dir,
            html_paths=dashboard_paths,
        )
        synced_files = list(sync_res.get("updated_files", []))

    return {
        "uf": target_uf,
        "year": target_year,
        "per_month": per_month_status,
        "annual_analytics": annual,
        "annual_outputs": annual_outputs,
        "annual_report_path": str(annual_report_path),
        "dashboard_sync": synced_files,
    }
