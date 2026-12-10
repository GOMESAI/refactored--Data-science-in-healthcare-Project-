"""File import, preservation, metadata sidecars, and execution history management."""

import json
import logging
import shutil
from datetime import datetime, timezone
from pathlib import Path
from typing import Dict, List, Optional

from acquisition.services.integrity_checker import find_duplicate_by_hash, validate_dbc_file


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def import_manual_dbc(
    source_path: Path,
    raw_dir: Path,
    source_origin: str = "manual_local",
    competency: str = "unknown",
    verify_decompress: bool = True,
) -> Dict[str, object]:
    """Validate and copy a local DBC file into raw_dir while preserving the original."""
    src = Path(source_path)
    dest_dir = Path(raw_dir)
    dest_dir.mkdir(parents=True, exist_ok=True)

    integrity = validate_dbc_file(src, verify_decompress=verify_decompress)
    if not integrity.valid:
        raise ValueError(integrity.error or "Invalid DBC file.")

    duplicate = find_duplicate_by_hash(dest_dir, integrity.sha256)
    if duplicate is not None:
        return {
            "status": "duplicate",
            "duplicate_of": str(duplicate),
            "imported_path": str(duplicate),
            "sha256": integrity.sha256,
            "size_bytes": integrity.size_bytes,
            "original_preserved": True,
        }

    dest_file = dest_dir / src.name
    if dest_file.exists():
        dest_file = dest_dir / f"{src.stem}_{integrity.sha256[:8]}{src.suffix}"

    shutil.copy2(src, dest_file)
    metadata = {
        "filename": dest_file.name,
        "original_path": str(src.resolve()),
        "imported_path": str(dest_file.resolve()),
        "source_origin": source_origin,
        "competency": competency,
        "imported_at": _utc_now_iso(),
        "sha256": integrity.sha256,
        "size_bytes": integrity.size_bytes,
    }
    meta_path = dest_dir / f"{dest_file.name}.meta.json"
    meta_path.write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding="utf-8")

    return {
        "status": "imported",
        "duplicate_of": None,
        "imported_path": str(dest_file),
        "metadata_path": str(meta_path),
        "sha256": integrity.sha256,
        "size_bytes": integrity.size_bytes,
        "original_preserved": True,
    }


def list_raw_dbc_files(raw_dir: Path) -> List[Dict[str, object]]:
    """List all .dbc files inside raw_dir alongside any saved metadata."""
    directory = Path(raw_dir)
    if not directory.exists():
        return []

    items: List[Dict[str, object]] = []
    for dbc in sorted(directory.glob("*.dbc")):
        meta_path = directory / f"{dbc.name}.meta.json"
        meta: Dict[str, object] = {}
        if meta_path.exists():
            try:
                meta = json.loads(meta_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                meta = {}
        items.append(
            {
                "filename": dbc.name,
                "path": str(dbc),
                "size_bytes": dbc.stat().st_size,
                "competency": meta.get("competency", "unknown"),
                "source_origin": meta.get("source_origin", "unknown"),
                "imported_at": meta.get("imported_at", ""),
                "sha256": meta.get("sha256", ""),
            }
        )
    return items


def record_execution_event(logs_dir: Path, event: Dict[str, object]) -> Path:
    """Append an execution record to logs/execution_history.jsonl and logs/acquisition.log."""
    log_root = Path(logs_dir)
    log_root.mkdir(parents=True, exist_ok=True)

    history_file = log_root / "execution_history.jsonl"
    with history_file.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(event, ensure_ascii=False) + "\n")

    log_file = log_root / "acquisition.log"
    logger = logging.getLogger("health_data_acquisition")
    logger.setLevel(logging.INFO)
    if not any(isinstance(h, logging.FileHandler) and Path(h.baseFilename) == log_file.resolve() for h in logger.handlers):
        handler = logging.FileHandler(log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s | %(levelname)s | %(message)s"))
        logger.addHandler(handler)

    logger.info(
        "id=%s mode=%s source=%s competency=%s read=%s processed=%s status=%s errors=%s warnings=%s",
        event.get("execution_id"),
        event.get("extraction_mode"),
        event.get("source_file"),
        event.get("competency"),
        event.get("records_read"),
        event.get("records_processed"),
        event.get("validation_status"),
        len(event.get("errors", [])),
        len(event.get("warnings", [])),
    )
    return history_file


def read_execution_history(logs_dir: Path, limit: Optional[int] = None) -> List[Dict[str, object]]:
    """Read execution history entries newest-first from logs/execution_history.jsonl."""
    history_file = Path(logs_dir) / "execution_history.jsonl"
    if not history_file.exists():
        return []

    records: List[Dict[str, object]] = []
    for line in history_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            records.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    records.reverse()
    return records[:limit] if limit else records


def write_execution_manifest(
    logs_dir: Path,
    execution_id: str,
    manifest_data: Dict[str, object],
) -> Path:
    """Write or update an execution manifest inside logs/manifests/ atomically."""
    manifests_dir = Path(logs_dir) / "manifests"
    manifests_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = manifests_dir / f"{execution_id}.manifest.json"
    tmp_path = manifests_dir / f"{execution_id}.manifest.json.tmp"
    tmp_path.write_text(json.dumps(manifest_data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp_path.replace(manifest_path)
    return manifest_path


def find_interrupted_executions(logs_dir: Path) -> List[Dict[str, object]]:
    """Return any execution manifests left in RUNNING state (interrupted runs)."""
    manifests_dir = Path(logs_dir) / "manifests"
    if not manifests_dir.exists():
        return []
    interrupted: List[Dict[str, object]] = []
    for mf in sorted(manifests_dir.glob("*.manifest.json")):
        try:
            data = json.loads(mf.read_text(encoding="utf-8"))
            if data.get("status") == "RUNNING":
                data["manifest_path"] = str(mf)
                interrupted.append(data)
        except (OSError, json.JSONDecodeError):
            continue
    return interrupted


def find_duplicate_execution(
    logs_dir: Path,
    source_sha256: str,
    competency: str,
    pipeline_version: str,
) -> Optional[Dict[str, object]]:
    """Check whether an identical (sha256, competency, pipeline_version) already succeeded."""
    if not source_sha256:
        return None
    for event in read_execution_history(logs_dir):
        if (
            event.get("source_sha256") == source_sha256
            and event.get("competency") == competency
            and event.get("pipeline_version") == pipeline_version
            and event.get("validation_status") in {"PASSED", "PASSED_WITH_WARNINGS"}
        ):
            return event
    return None
