"""Shared acquisition and pilot extraction orchestrator for CLI and local UI."""

import ftplib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, Optional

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
from src.epidemiological_analytics import compute_epidemiological_expansion
from src.extract_pilot import export_dataframe, load_config, read_dbc_to_dataframe
from src.transform_clean import ETL_VERSION, RULES_VERSION, transform_with_rejected
from src.validate_data import validate_admissions_dataset

PIPELINE_VERSION = ETL_VERSION
FULL_EXTRACTION_CONFIRM_PHRASE = "AUTHORIZE_FULL_2015_2025"

MODE_MANUAL = "MANUAL"
MODE_PILOT_DOWNLOAD = "PILOT_DOWNLOAD"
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
        raw_exports = export_dataframe(raw_df, processed_dir, f"{src_dbc.stem}_raw", formats=output_formats)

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
            rej_exports = export_dataframe(rejected_df, validated_dir, f"{src_dbc.stem}_rejected", formats=("csv",))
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
        generated_report = _write_pilot_report(
            Path(report_path) if report_path else Path("docs/pilot_extraction_report.md"),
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


def run_full_extraction(
    config_path: Path = Path("config/project_config.yaml"),
    confirm_authorized: bool = False,
    confirmation_phrase: str = "",
) -> None:
    """Mode 3: Explicitly locked until pilot approval, config unlock, and explicit confirmation."""
    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    if not acq_cfg.get("pilot_approved", False) or not acq_cfg.get("full_extraction_enabled", False):
        raise PermissionError(
            "MODE 3 (FULL_EXTRACTION) is DISABLED until the pilot extraction is validated and approved."
        )
    if not confirm_authorized or confirmation_phrase != FULL_EXTRACTION_CONFIRM_PHRASE:
        raise PermissionError(
            "MODE 3 requires explicit CLI/Python confirmation "
            f"(confirm_authorized=True and confirmation_phrase='{FULL_EXTRACTION_CONFIRM_PHRASE}')."
        )
    raise NotImplementedError("Full extraction orchestration awaits Phase 5 batch scheduling authorization.")
