"""Automatic snapshot synchronization for the static Harness Demo tab in HTML dashboards.

Reads the latest real execution record from `logs/execution_history.jsonl`, the validated
CSV/Parquet dataset metrics (5 age strata & ICD-10 groups), and `config/project_config.yaml`,
then updates `DEFAULT_HARNESS_SNAPSHOT` inside `PAINEL_ESTUDOS.html` and `index.html`.
"""

import json
import re
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

import pandas as pd

from acquisition.services.file_manager import read_execution_history
from acquisition.services.integrity_checker import compute_sha256
from src.extract_pilot import load_config

SNAPSHOT_START_MARKER = "// <HARNESS_SNAPSHOT_START>"
SNAPSHOT_END_MARKER = "// <HARNESS_SNAPSHOT_END>"

AGE_STRATA_SPEC = [
    ("< 1 year", "Menores de 1 ano"),
    ("1 to 4 years", "1 a 4 anos"),
    ("5 to 9 years", "5 a 9 anos"),
    ("10 to 14 years", "10 a 14 anos"),
    ("15 to 17 years", "15 a 17 anos"),
]

ICD10_GROUP_SPEC = [
    ("depressive_episodes", "Depressive episodes (F32–F33)", "Episódios depressivos (F32–F33)"),
    ("mental_behavioral_disorders", "Mental & behavioral disorders (other F00–F99)", "Transtornos mentais (outros F00–F99)"),
    ("intentional_self_harm", "Intentional self-harm (X60–X84 in DIAG_PRINC)", "Lesões autoprovocadas (X60–X84 em DIAG_PRINC)"),
    ("other_or_unmapped", "Other pediatric hospitalizations (0–17)", "Demais internações pediátricas (0–17)"),
]


def summarize_validated_dataframe(df: Optional[pd.DataFrame]) -> Dict[str, List[Dict[str, Any]]]:
    """Compute exact 5 age-stratum and ICD-10 group counts from a validated DataFrame."""
    age_counts = df["FAIXA_ETARIA"].astype(str).value_counts().to_dict() if df is not None and "FAIXA_ETARIA" in df.columns else {}
    icd_counts = df["GRUPO_CID10"].astype(str).value_counts().to_dict() if df is not None and "GRUPO_CID10" in df.columns else {}

    age_strata = [
        {"labelEn": label_en, "labelPt": label_pt, "count": int(age_counts.get(label_en, 0))}
        for label_en, label_pt in AGE_STRATA_SPEC
    ]
    icd10_groups = [
        {"labelEn": label_en, "labelPt": label_pt, "count": int(icd_counts.get(key, 0))}
        for key, label_en, label_pt in ICD10_GROUP_SPEC
    ]
    return {"age_strata": age_strata, "icd10_groups": icd10_groups}


def _load_validated_df(event: Dict[str, Any]) -> Optional[pd.DataFrame]:
    """Load the latest validated CSV or Parquet output referenced by an execution event."""
    validated_locs = (event.get("output_locations") or {}).get("validated") or {}
    csv_path = validated_locs.get("csv")
    pq_path = validated_locs.get("parquet")
    if csv_path and Path(csv_path).exists():
        return pd.read_csv(csv_path, dtype=str, low_memory=False)
    if pq_path and Path(pq_path).exists():
        return pd.read_parquet(pq_path)
    return None


def _summarize_rejected_csv(csv_path_str: Optional[str]) -> Optional[Dict[str, int]]:
    """Compute exact rejected count and post-MUNIC_RES rejected rows from *_rejected.csv."""
    if not csv_path_str:
        return None
    path = Path(csv_path_str)
    if not path.exists():
        return None
    rej_df = pd.read_csv(path, usecols=["REJECTION_REASON"], dtype=str)
    total = int(len(rej_df))
    passed_munic = int((rej_df["REJECTION_REASON"].astype(str) != "MUNIC_RES_MISMATCH").sum())
    return {"total_rejected": total, "post_munic_rejected": passed_munic}


def _read_source_metadata(source_path_str: str, default_uf: str) -> Dict[str, Any]:
    """Read SHA-256 and byte size from companion .meta.json or directly from source file."""
    src_path = Path(source_path_str)
    meta_path = src_path.with_name(f"{src_path.name}.meta.json")
    info: Dict[str, Any] = {"size_bytes": 0, "sha256": "", "uf": default_uf}
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            info["size_bytes"] = int(meta.get("size_bytes", 0))
            info["sha256"] = str(meta.get("sha256", ""))
            info["uf"] = str(meta.get("uf") or default_uf).upper()
            return info
        except (OSError, json.JSONDecodeError, ValueError):
            pass

    if src_path.exists() and src_path.is_file():
        info["size_bytes"] = int(src_path.stat().st_size)
        info["sha256"] = compute_sha256(src_path)
    return info


def build_dashboard_snapshot(
    config_path: Path = Path("config/project_config.yaml"),
    logs_dir: Path = Path("logs"),
    event: Optional[Dict[str, Any]] = None,
    audit: Optional[Dict[str, int]] = None,
    validated_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Build a structured snapshot dict matching `DEFAULT_HARNESS_SNAPSHOT` in HTML."""
    cfg = load_config(Path(config_path))
    acq_cfg = cfg.get("acquisition", {})
    default_uf = str(acq_cfg.get("default_uf", "MG")).upper()
    pilot_approved = bool(acq_cfg.get("pilot_approved", False))
    mode3_locked = not (pilot_approved and bool(acq_cfg.get("full_extraction_enabled", False)))

    if event is None:
        history = read_execution_history(Path(logs_dir))
        if not history:
            raise FileNotFoundError(f"No execution history found in {logs_dir / 'execution_history.jsonl'}")
        event = history[0]

    df = validated_df if validated_df is not None else _load_validated_df(event)
    distributions = summarize_validated_dataframe(df)

    source_file = str(event.get("source_file", "")).replace("\\", "/")
    src_meta = _read_source_metadata(str(event.get("source_file", "")), default_uf)

    records_read = int(event.get("records_read", 0))
    records_processed = int(event.get("records_processed", len(df) if df is not None else 0))

    if audit:
        after_munic_res = int(audit.get("after_munic_res_filter", records_processed))
        rejected_rows = int(audit.get("rejected_rows", max(0, records_read - records_processed)))
    else:
        rejected_path = ((event.get("output_locations") or {}).get("rejected") or {}).get("csv")
        rej_summary = _summarize_rejected_csv(rejected_path)
        if rej_summary is not None:
            rejected_rows = rej_summary["total_rejected"]
            after_munic_res = records_processed + rej_summary["post_munic_rejected"]
        else:
            rejected_rows = max(0, records_read - records_processed)
            after_munic_res = records_processed

    comp = str(event.get("competency", "unknown"))
    src_name = Path(source_file).name if source_file else "pilot.dbc"
    lock_note_en = (
        "Mode 3 stays locked until full-extraction phase authorization."
        if mode3_locked
        else "Mode 3 unlocked for authorized full extraction."
    )
    lock_note_pt = (
        "Modo 3 permanece bloqueado até autorização da etapa completa."
        if mode3_locked
        else "Modo 3 liberado para extração completa autorizada."
    )
    approval_en = "approved after human review" if pilot_approved else "executed and awaiting human sign-off"
    approval_pt = "homologado após revisão humana" if pilot_approved else "executado e aguardando homologação humana"

    return {
        "execution_id": str(event.get("execution_id", "")),
        "competency": comp,
        "uf": src_meta["uf"],
        "source_file": source_file,
        "size_bytes": int(src_meta["size_bytes"]),
        "sha256": str(src_meta["sha256"]),
        "validation_status": str(event.get("validation_status", "UNKNOWN")),
        "pilot_approved": pilot_approved,
        "mode3_locked": mode3_locked,
        "records_read": records_read,
        "after_munic_res": after_munic_res,
        "records_processed": records_processed,
        "rejected_rows": rejected_rows,
        "age_strata": distributions["age_strata"],
        "icd10_groups": distributions["icd10_groups"],
        "noteEn": f"Latest run on {src_name} ({comp}) {approval_en}. {lock_note_en}",
        "notePt": f"Última execução em {src_name} ({comp}) {approval_pt}. {lock_note_pt}",
    }


def _format_js_snapshot_block(snapshot: Dict[str, Any]) -> str:
    """Format snapshot JSON indented to match the surrounding inline <script> block."""
    raw_json = json.dumps(snapshot, indent=2, ensure_ascii=False)
    indented = "\n".join(f"    {line}" if idx > 0 else line for idx, line in enumerate(raw_json.splitlines()))
    return f"    {SNAPSHOT_START_MARKER}\n    const DEFAULT_HARNESS_SNAPSHOT = {indented};\n    {SNAPSHOT_END_MARKER}"


def update_dashboard_html_snapshot(
    snapshot: Dict[str, Any],
    html_paths: Iterable[Path] = (Path("PAINEL_ESTUDOS.html"), Path("index.html")),
) -> List[str]:
    """Update `DEFAULT_HARNESS_SNAPSHOT` in each existing HTML file cleanly."""
    replacement = _format_js_snapshot_block(snapshot)
    marker_pattern = re.compile(
        rf"[ \t]*{re.escape(SNAPSHOT_START_MARKER)}.*?{re.escape(SNAPSHOT_END_MARKER)}",
        re.DOTALL,
    )
    fallback_pattern = re.compile(
        r"[ \t]*const DEFAULT_HARNESS_SNAPSHOT = \{.*?\n[ \t]*\};",
        re.DOTALL,
    )

    updated: List[str] = []
    for candidate in html_paths:
        path = Path(candidate)
        if not path.exists() or not path.is_file():
            continue
        content = path.read_text(encoding="utf-8")
        if SNAPSHOT_START_MARKER in content and SNAPSHOT_END_MARKER in content:
            new_content, count = marker_pattern.subn(lambda _: replacement, content, count=1)
        else:
            new_content, count = fallback_pattern.subn(lambda _: replacement, content, count=1)
        if count != 1:
            raise ValueError(f"Could not locate DEFAULT_HARNESS_SNAPSHOT block in {path}")
        path.write_text(new_content, encoding="utf-8", newline="\n")
        updated.append(str(path))
    return updated


def sync_dashboard_from_latest(
    config_path: Path = Path("config/project_config.yaml"),
    logs_dir: Path = Path("logs"),
    html_paths: Iterable[Path] = (Path("PAINEL_ESTUDOS.html"), Path("index.html")),
    event: Optional[Dict[str, Any]] = None,
    audit: Optional[Dict[str, int]] = None,
    validated_df: Optional[pd.DataFrame] = None,
) -> Dict[str, Any]:
    """Build snapshot from latest execution (or provided event) and update HTML dashboards."""
    snapshot = build_dashboard_snapshot(
        config_path=config_path,
        logs_dir=logs_dir,
        event=event,
        audit=audit,
        validated_df=validated_df,
    )
    updated_files = update_dashboard_html_snapshot(snapshot, html_paths=html_paths)
    return {"snapshot": snapshot, "updated_files": updated_files}
