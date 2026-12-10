"""Shared acquisition and pilot extraction orchestrator for CLI and local UI."""

import ftplib
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable, Dict, Iterable, Optional

from acquisition.services.dashboard_sync import sync_dashboard_from_latest
from acquisition.services.file_manager import (
    import_manual_dbc,
    record_execution_event,
)
from acquisition.services.integrity_checker import (
    compute_sha256,
    find_duplicate_by_hash,
    validate_dbc_file,
)
from src.extract_pilot import export_dataframe, load_config, read_dbc_to_dataframe
from src.transform_clean import transform_with_rejected
from src.validate_data import validate_admissions_dataset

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


def _write_pilot_report(
    report_path: Path,
    execution_event: Dict[str, object],
    audit_counts: Dict[str, int],
    validation_dict: Dict[str, object],
    columns_found: list[str],
) -> Path:
    """Generate docs/pilot_extraction_report.md from verified pilot run outputs."""
    report_path.parent.mkdir(parents=True, exist_ok=True)
    checks_rows = "\n".join(
        f"| `{c['check']}` | {c['status']} | {c['detail']} |"
        for c in validation_dict.get("checks", [])
    )
    errors_md = "\n".join(f"- {e}" for e in execution_event.get("errors", [])) or "- None"
    warnings_md = "\n".join(f"- {w}" for w in execution_event.get("warnings", [])) or "- None"
    cols_md = ", ".join(f"`{c}`" for c in columns_found)

    content = f"""# Pilot Extraction Technical Report

- **Execution ID:** `{execution_event['execution_id']}`
- **Timestamp (UTC):** {execution_event['timestamp']}
- **Source File:** `{execution_event['source_file']}`
- **Competency:** `{execution_event['competency']}`
- **Extraction Mode:** `{execution_event['extraction_mode']}`
- **Validation Status:** `{execution_event['validation_status']}`

## 1. Record & Audit Counts

| Metric | Count |
| --- | ---: |
| Raw records read from DBC | {audit_counts.get('raw_rows', 0)} |
| After `MUNIC_RES` filter | {audit_counts.get('after_munic_res_filter', 0)} |
| After `0–17` age filter | {audit_counts.get('after_age_0_17_filter', 0)} |
| After date consistency validation | {audit_counts.get('after_date_validation', 0)} |
| Rejected records (saved separately) | {audit_counts.get('rejected_rows', 0)} |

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
"""
    report_path.write_text(content, encoding="utf-8")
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
) -> Dict[str, object]:
    """Execute end-to-end pilot extraction, transformation, validation, report, and logs."""
    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    processed_dir = Path(acq_cfg.get("processed_dir", "data/processed"))
    validated_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
    logs_dir = Path(acq_cfg.get("logs_dir", "logs"))

    exec_id = f"exec-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:6]}"
    src_dbc = Path(dbc_path)
    integrity = validate_dbc_file(src_dbc, verify_decompress=verify_decompress)
    if not integrity.valid:
        fail_event = {
            "execution_id": exec_id,
            "timestamp": _utc_now_iso(),
            "source_file": str(src_dbc),
            "competency": competency,
            "extraction_mode": mode,
            "records_read": 0,
            "records_processed": 0,
            "validation_status": "FAILED",
            "output_locations": {},
            "errors": [integrity.error or "Invalid DBC integrity."],
            "warnings": [],
        }
        record_execution_event(logs_dir, fail_event)
        raise ValueError(integrity.error)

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
    val_exports = export_dataframe(clean_df, validated_dir, f"{src_dbc.stem}_validated", formats=output_formats)

    output_locations: Dict[str, object] = {
        "raw_converted": raw_exports,
        "validated": val_exports,
    }
    if not rejected_df.empty:
        rej_exports = export_dataframe(rejected_df, validated_dir, f"{src_dbc.stem}_rejected", formats=("csv",))
        output_locations["rejected"] = rej_exports

    event = {
        "execution_id": exec_id,
        "timestamp": _utc_now_iso(),
        "source_file": str(src_dbc),
        "competency": competency,
        "extraction_mode": mode,
        "records_read": int(len(raw_df)),
        "records_processed": int(len(clean_df)),
        "validation_status": val_report.status,
        "output_locations": output_locations,
        "errors": val_report.errors,
        "warnings": val_report.warnings,
    }
    generated_report = _write_pilot_report(
        Path(report_path) if report_path else Path("docs/pilot_extraction_report.md"),
        event,
        audit,
        val_report.to_dict(),
        list(raw_df.columns),
    )
    event["output_locations"]["pilot_report"] = str(generated_report)
    record_execution_event(logs_dir, event)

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

    result: Dict[str, object] = {
        "execution": event,
        "audit": audit,
        "validation": val_report.to_dict(),
        "columns_found": list(raw_df.columns),
    }
    if dashboard_sync_result is not None:
        result["dashboard_sync"] = dashboard_sync_result["updated_files"]
    return result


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


def run_full_extraction(config_path: Path = Path("config/project_config.yaml")) -> None:
    """Mode 3: Explicitly locked until pilot extraction is validated and approved."""
    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    if not acq_cfg.get("pilot_approved", False) or not acq_cfg.get("full_extraction_enabled", False):
        raise PermissionError(
            "MODE 3 (FULL_EXTRACTION) is DISABLED until the pilot extraction is validated and approved."
        )
    raise NotImplementedError("Full extraction orchestration awaits post-pilot approval.")
