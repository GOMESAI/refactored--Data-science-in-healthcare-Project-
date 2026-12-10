"""Auditable temporal coverage matrix (2015–2025) for SIH/SUS Extraction Harness."""

import ftplib
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Set

from acquisition.services.file_manager import read_execution_history
from acquisition.services.integrity_checker import compute_sha256, validate_dbc_file
from src.extract_pilot import load_config

STATUS_AVAILABLE_VALIDATED = "AVAILABLE_VALIDATED"
STATUS_AVAILABLE_UNVALIDATED = "AVAILABLE_UNVALIDATED"
STATUS_MISSING_FILE = "MISSING_FILE"
STATUS_INTEGRITY_FAILED = "INTEGRITY_FAILED"
STATUS_PENDING_VERIFICATION = "PENDING_VERIFICATION"

STATUS_LABELS = {
    STATUS_AVAILABLE_VALIDATED: "Competência disponível e validada",
    STATUS_AVAILABLE_UNVALIDATED: "Competência disponível, mas não validada",
    STATUS_MISSING_FILE: "Arquivo ausente",
    STATUS_INTEGRITY_FAILED: "Falha de integridade",
    STATUS_PENDING_VERIFICATION: "Competência pendente de verificação",
}


def _expected_rd_name(uf: str, year: int, month: int) -> str:
    return f"RD{uf.upper()}{str(year)[-2:]}{month:02d}.dbc"


def _list_remote_ftp_filenames(
    host: str,
    directory: str,
    timeout: int = 20,
    ftp_factory: Callable[..., ftplib.FTP] = ftplib.FTP,
) -> Optional[Set[str]]:
    """Query directory names from DATASUS FTP without downloading files."""
    try:
        with ftp_factory(host, timeout=timeout) as ftp:
            ftp.login()
            ftp.cwd(directory)
            return {Path(name).name.upper() for name in ftp.nlst()}
    except Exception:
        return None


def _index_passing_runs(history: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    """Return latest passing/warning execution keyed by (competency, sha256) and filename."""
    indexed: Dict[str, Dict[str, Any]] = {}
    for event in history:
        status = str(event.get("validation_status", ""))
        rec = event.get("reconciliation") or {}
        balanced = rec.get("reconciliation_balanced", True)
        if status in {"PASSED", "PASSED_WITH_WARNINGS"} and balanced:
            comp = str(event.get("competency", ""))
            sha = str(event.get("source_sha256", ""))
            src_name = Path(str(event.get("source_file", ""))).name.upper()
            if sha:
                indexed[f"sha:{comp}:{sha}"] = event
            if src_name:
                indexed.setdefault(f"file:{comp}:{src_name}", event)
    return indexed


def _index_failed_runs(history: List[Dict[str, Any]]) -> Dict[str, Dict[str, Any]]:
    failed: Dict[str, Dict[str, Any]] = {}
    for event in history:
        if str(event.get("validation_status", "")) == "FAILED":
            src_name = Path(str(event.get("source_file", ""))).name.upper()
            comp = str(event.get("competency", ""))
            if src_name:
                failed.setdefault(f"file:{comp}:{src_name}", event)
    return failed


def build_coverage_matrix(
    config_path: Path = Path("config/project_config.yaml"),
    uf: Optional[str] = None,
    check_remote: bool = False,
    verify_decompress: bool = False,
    write_artifacts: bool = True,
    json_out_path: Optional[Path] = None,
    md_out_path: Optional[Path] = None,
    ftp_factory: Callable[..., ftplib.FTP] = ftplib.FTP,
) -> Dict[str, Any]:
    """Audit 2015–2025 monthly SIH/SUS competency availability, integrity, and validation."""
    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    scope_cfg = cfg.get("scope", {})

    target_uf = str(uf or acq_cfg.get("default_uf", "MG")).strip().upper()
    start_year = int(scope_cfg.get("period_start_year", 2015))
    end_year = int(scope_cfg.get("period_end_year", 2025))
    raw_dir = Path(acq_cfg.get("raw_dir", "data/raw/sihsus"))
    logs_dir = Path(acq_cfg.get("logs_dir", "logs"))

    ftp_host = str(acq_cfg.get("official_ftp_host", "ftp.datasus.gov.br"))
    ftp_dir = str(acq_cfg.get("official_ftp_dir", "/dissemin/publicos/SIHSUS/200801_/Dados"))
    remote_names: Optional[Set[str]] = (
        _list_remote_ftp_filenames(ftp_host, ftp_dir, ftp_factory=ftp_factory)
        if check_remote
        else None
    )

    history = read_execution_history(logs_dir)
    passing_idx = _index_passing_runs(history)
    failed_idx = _index_failed_runs(history)

    entries: List[Dict[str, Any]] = []
    counts: Dict[str, int] = {status: 0 for status in STATUS_LABELS}
    year_summary: Dict[int, Dict[str, int]] = {}

    for year in range(start_year, end_year + 1):
        y_counts = {status: 0 for status in STATUS_LABELS}
        for month in range(1, 13):
            competency = f"{year}-{month:02d}"
            filename = _expected_rd_name(target_uf, year, month)
            local_path = raw_dir / filename
            meta_path = raw_dir / f"{filename}.meta.json"

            file_availability = "ABSENT_LOCALLY"
            integrity_status = "NOT_CHECKED"
            validation_status = "NOT_EXECUTED"
            coverage_status = STATUS_PENDING_VERIFICATION
            execution_id: Optional[str] = None
            sha256: Optional[str] = None

            if local_path.exists() and local_path.is_file():
                file_availability = "LOCAL_PRESENT"
                check = validate_dbc_file(local_path, verify_decompress=verify_decompress)
                sha256 = check.sha256

                meta_mismatch = False
                if meta_path.exists():
                    try:
                        meta = json.loads(meta_path.read_text(encoding="utf-8"))
                        expected_sha = str(meta.get("sha256", ""))
                        if expected_sha and compute_sha256(local_path) != expected_sha:
                            meta_mismatch = True
                    except (OSError, json.JSONDecodeError):
                        meta_mismatch = True

                if not check.valid or meta_mismatch:
                    integrity_status = "FAILED"
                    validation_status = "FAILED"
                    coverage_status = STATUS_INTEGRITY_FAILED
                else:
                    integrity_status = "VERIFIED"
                    match_run = passing_idx.get(f"sha:{competency}:{check.sha256}") or passing_idx.get(
                        f"file:{competency}:{filename.upper()}"
                    )
                    if match_run is not None:
                        validation_status = str(match_run.get("validation_status", "PASSED"))
                        execution_id = str(match_run.get("execution_id", ""))
                        coverage_status = STATUS_AVAILABLE_VALIDATED
                    elif f"file:{competency}:{filename.upper()}" in failed_idx:
                        validation_status = "FAILED"
                        coverage_status = STATUS_INTEGRITY_FAILED
                    else:
                        validation_status = "NOT_VALIDATED"
                        coverage_status = STATUS_AVAILABLE_UNVALIDATED
            elif remote_names is not None:
                if filename.upper() in remote_names:
                    file_availability = "REMOTE_AVAILABLE_NOT_DOWNLOADED"
                    coverage_status = STATUS_PENDING_VERIFICATION
                else:
                    file_availability = "REMOTE_MISSING"
                    coverage_status = STATUS_MISSING_FILE

            counts[coverage_status] += 1
            y_counts[coverage_status] += 1
            entries.append(
                {
                    "uf": target_uf,
                    "year": year,
                    "month": month,
                    "competency": competency,
                    "filename": filename,
                    "file_availability": file_availability,
                    "integrity_status": integrity_status,
                    "validation_status": validation_status,
                    "coverage_status": coverage_status,
                    "coverage_label_pt": STATUS_LABELS[coverage_status],
                    "sha256": sha256,
                    "execution_id": execution_id,
                }
            )
        year_summary[year] = y_counts

    validated_list = [e["competency"] for e in entries if e["coverage_status"] == STATUS_AVAILABLE_VALIDATED]
    report: Dict[str, Any] = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "uf": target_uf,
        "period": f"{start_year}-{end_year}",
        "total_competencies": len(entries),
        "remote_checked": bool(remote_names is not None),
        "mode3_locked": not (bool(acq_cfg.get("pilot_approved", False)) and bool(acq_cfg.get("full_extraction_enabled", False))),
        "full_series_complete": len(validated_list) == len(entries) and len(entries) > 0,
        "counts": counts,
        "validated_competencies": validated_list,
        "year_summary": year_summary,
        "entries": entries,
    }

    if write_artifacts:
        target_json = Path(json_out_path) if json_out_path else (logs_dir / "coverage_matrix.json")
        target_md = Path(md_out_path) if md_out_path else Path("docs/temporal_coverage_report.md")
        target_json.parent.mkdir(parents=True, exist_ok=True)
        target_md.parent.mkdir(parents=True, exist_ok=True)
        target_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8", newline="\n")
        target_md.write_text(_render_coverage_markdown(report), encoding="utf-8", newline="\n")
        report["artifacts"] = {"json": str(target_json), "markdown": str(target_md)}

    return report


def _render_coverage_markdown(report: Dict[str, Any]) -> str:
    counts = report["counts"]
    lines = [
        f"# Temporal Coverage Report ({report['period']} · UF {report['uf']})",
        "",
        f"- **Generated (UTC):** {report['generated_at']}",
        f"- **Total Monthly Competencies in Scope:** `{report['total_competencies']}`",
        f"- **Remote FTP Availability Checked:** `{report['remote_checked']}`",
        f"- **Full Series (`{report['period']}`) Complete:** `{report['full_series_complete']}`",
        f"- **Mode 3 Status:** `{'LOCKED' if report['mode3_locked'] else 'UNLOCKED'}`",
        "",
        "> **Methodological Notice:** Only verified competencies below have empirical execution evidence. Unverified competencies remain tracked explicitly as pending or absent—never declared complete without verified artifacts.",
        "",
        "## 1. Status Summary",
        "",
        "| Status Code | Meaning (PT-BR) | Count |",
        "| --- | --- | ---: |",
    ]
    for code, label in STATUS_LABELS.items():
        lines.append(f"| `{code}` | {label} | {counts.get(code, 0)} |")

    lines.extend(
        [
            "",
            "## 2. Annual Breakdown Matrix (`2015–2025`)",
            "",
            "| Year | Validated | Unvalidated | Integrity Failed | Missing | Pending Verification |",
            "| ---: | ---: | ---: | ---: | ---: | ---: |",
        ]
    )
    for year, ys in report["year_summary"].items():
        lines.append(
            f"| {year} | {ys[STATUS_AVAILABLE_VALIDATED]} | {ys[STATUS_AVAILABLE_UNVALIDATED]} | "
            f"{ys[STATUS_INTEGRITY_FAILED]} | {ys[STATUS_MISSING_FILE]} | {ys[STATUS_PENDING_VERIFICATION]} |"
        )

    lines.extend(["", "## 3. Verified & Flagged Non-Pending Competencies", ""])
    non_pending = [e for e in report["entries"] if e["coverage_status"] != STATUS_PENDING_VERIFICATION]
    if not non_pending:
        lines.append("- No competencies verified or flagged yet.")
    else:
        lines.append("| Competency | Filename | Availability | Integrity | Validation | Coverage Status | Execution ID |")
        lines.append("| --- | --- | --- | --- | --- | --- | --- |")
        for e in non_pending:
            lines.append(
                f"| `{e['competency']}` | `{e['filename']}` | {e['file_availability']} | {e['integrity_status']} | "
                f"{e['validation_status']} | `{e['coverage_status']}` | `{e['execution_id'] or '-'}` |"
            )

    lines.append("")
    return "\n".join(lines)
