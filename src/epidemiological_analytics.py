"""Epidemiological Expansion & Length-of-Stay Analytics Engine (SIH/SUS Accepted AIHs).

Operates strictly on accepted inpatient AIH records produced by the Extraction Harness
(`src/transform_clean.py` + `src/validate_data.py`), preserving raw immutability,
unique AIH counting via `N_AIH`, and non-extrapolation methodological guardrails.
"""

from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple
import json
import re

import pandas as pd

ANALYTICS_VERSION = "1.2.0"
REPO_BLOB_BASE_URL = (
    "https://github.com/GOMESAI/refactored--Data-science-in-healthcare-Project-/blob/main"
)

AGE_STRATA_ORDER: List[Tuple[str, str]] = [
    ("< 1 year", "Menores de 1 ano"),
    ("1 to 4 years", "1 a 4 anos"),
    ("5 to 9 years", "5 a 9 anos"),
    ("10 to 14 years", "10 a 14 anos"),
    ("15 to 17 years", "15 a 17 anos"),
]
UNCLASSIFIED_AGE_KEY = "Missing / Invalid / Unclassifiable Age"
UNCLASSIFIED_AGE_PT = "Idade ausente / inválida / não classificável"

CHAPTER_V_SUBGROUPS: List[Tuple[str, str, str]] = [
    (
        "depressive_episodes",
        "Depressive episodes (F32–F33)",
        "Episódios depressivos (F32–F33)",
    ),
    (
        "mood_disorders",
        "Other mood disorders (F30–F31, F34–F39)",
        "Outros transtornos do humor (F30–F31, F34–F39)",
    ),
    (
        "mental_behavioral_disorders",
        "Other Chapter V disorders (F00–F29, F40–F99)",
        "Outros transtornos do Cap. V (F00–F29, F40–F99)",
    ),
]

ACTIVE_SECONDARY_COLUMNS: List[str] = [f"DIAGSEC{i}" for i in range(1, 10)]
ASSOCIATED_DIAG_COLUMNS: List[str] = ["CID_ASSO", "CID_MORTE", "CID_NOTIF"]
ALL_INSPECTED_SECONDARY_COLUMNS: List[str] = (
    ["DIAG_SECUN"] + ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS
)

X60_X84_PREFIXES: Tuple[str, ...] = ("X6", "X7", "X80", "X81", "X82", "X83", "X84")
UNDETERMINED_INTENT_PREFIXES: Tuple[str, ...] = ("Y1", "Y2", "Y30", "Y31", "Y32", "Y33", "Y34")
DRUG_POISONING_PREFIXES: Tuple[str, ...] = tuple(f"T{n}" for n in range(36, 51))
ANIMAL_VENOM_PREFIX = "T63"
TPDISEC_COLUMNS: List[str] = [f"TPDISEC{i}" for i in range(1, 10)]

_AGE_STRATUM_MIDPOINT: Dict[str, float] = {
    "< 1 year": 0.0,
    "1 to 4 years": 2.0,
    "5 to 9 years": 7.0,
    "10 to 14 years": 12.0,
    "15 to 17 years": 16.0,
}

PLAUSIBILITY_RULES_META: Dict[str, Dict[str, str]] = {
    "CPA_CAPV_UNDER5": {
        "flag": "AGE_CLINICAL_ANOMALY",
        "severity": "HIGH",
        "reasonEn": "Mood/depressive (F30–F39), substance (F10–F19), or psychotic (F20–F29) principal diagnosis recorded under 5 years of age — likely birth-year/DOB entry error or mother-infant record swap in SIH/SUS.",
        "reasonPt": "Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS.",
    },
    "CPA_SELFHARM_UNDER5": {
        "flag": "AGE_CLINICAL_ANOMALY",
        "severity": "HIGH",
        "reasonEn": "Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.",
        "reasonPt": "Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.",
    },
    "CPA_SELFHARM_5_TO_9": {
        "flag": "AGE_REVIEW_REQUIRED",
        "severity": "MEDIUM",
        "reasonEn": "Intentional self-harm code (X60–X84) recorded between 5 and 9 years — requires human clinical-epidemiological and vulnerability/coding review.",
        "reasonPt": "Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade.",
    },
    "CPA_DEPRESSIVE_5_TO_9": {
        "flag": "AGE_REVIEW_REQUIRED",
        "severity": "MEDIUM",
        "reasonEn": "Depressive episode diagnosis (F32–F33) recorded between 5 and 9 years — requires human verification of age encoding and clinical context.",
        "reasonPt": "Diagnóstico de episódio depressivo (F32–F33) registrado entre 5 e 9 anos — requer verificação humana da codificação etária e do contexto clínico.",
    },
}


def normalize_icd10_code(value: object) -> str:
    """Normalize an ICD-10 diagnostic code string, treating placeholders as empty."""
    if value is None or pd.isna(value):
        return ""
    text = str(value).strip().upper()
    if text in {"", "NONE", "NAN", "<NA>", "NAT", "0000"}:
        return ""
    return text


def is_chapter_v_code(code: str) -> bool:
    """Return True if normalized code belongs to ICD-10 Chapter V (F00–F99)."""
    return bool(code) and code.startswith("F")


def is_self_harm_code(code: str) -> bool:
    """Return True if normalized code falls inside ICD-10 X60–X84."""
    return bool(code) and code.startswith(X60_X84_PREFIXES)


def is_undetermined_intent_code(code: str) -> bool:
    """Return True if normalized code falls inside ICD-10 Y10–Y34."""
    return bool(code) and code.startswith(UNDETERMINED_INTENT_PREFIXES)


def is_drug_poisoning_code(code: str) -> bool:
    """Return True if normalized code falls inside ICD-10 T36–T50 (drugs/medications, excluding T63 venom)."""
    return bool(code) and code.startswith(DRUG_POISONING_PREFIXES)


def classify_external_cause_group(code: str) -> str:
    """Classify a secondary external-cause ICD-10 code cleanly without conflating intent."""
    clean = normalize_icd10_code(code)
    if not clean:
        return "none"
    if is_self_harm_code(clean):
        return "self_harm_x60_x84"
    if is_undetermined_intent_code(clean):
        return "undetermined_y10_y34"
    if clean.startswith("X4"):
        return "accidental_poisoning_x40_x49"
    if clean[0] in ("V", "W", "X", "Y"):
        return "other_external_v_y"
    return "none"


def _resolve_numeric_age(row: pd.Series) -> Optional[float]:
    """Resolve numeric age in years from IDADE_ANOS or validated FAIXA_ETARIA bucket."""
    val = row.get("IDADE_ANOS")
    if val is not None and not pd.isna(val):
        num = pd.to_numeric(val, errors="coerce")
        if not pd.isna(num):
            return float(num)
    faixa = str(row.get("FAIXA_ETARIA", "") or "").strip()
    return _AGE_STRATUM_MIDPOINT.get(faixa)


def evaluate_clinical_plausibility(
    row: pd.Series,
    diag_cols: Optional[Sequence[str]] = None,
) -> Dict[str, str]:
    """Evaluate clinical-age plausibility without removing records from raw totals."""
    cols = list(diag_cols) if diag_cols is not None else ALL_INSPECTED_SECONDARY_COLUMNS
    age_years = _resolve_numeric_age(row)
    prin_code = normalize_icd10_code(row.get("DIAG_PRINC"))

    sec_pairs = _extract_row_secondary_codes(row, [c for c in cols if c != "DIAG_PRINC"])
    all_codes = ([prin_code] if prin_code else []) + [code for _, code in sec_pairs]
    has_x = any(is_self_harm_code(code) for code in all_codes)

    rule_id: Optional[str] = None
    if age_years is not None:
        if age_years < 5.0 and prin_code.startswith(("F1", "F2", "F3")):
            rule_id = "CPA_CAPV_UNDER5"
        elif age_years < 5.0 and has_x:
            rule_id = "CPA_SELFHARM_UNDER5"
        elif 5.0 <= age_years < 10.0 and has_x:
            rule_id = "CPA_SELFHARM_5_TO_9"
        elif 5.0 <= age_years < 10.0 and prin_code.startswith(("F32", "F33")):
            rule_id = "CPA_DEPRESSIVE_5_TO_9"

    if rule_id:
        meta = PLAUSIBILITY_RULES_META[rule_id]
        return {
            "flag": meta["flag"],
            "severity": meta["severity"],
            "rule_id": rule_id,
            "reason_en": meta["reasonEn"],
            "reason_pt": meta["reasonPt"],
        }
    return {
        "flag": "PLAUSIBLE",
        "severity": "OK",
        "rule_id": "",
        "reason_en": "Clinically plausible age and diagnostic pairing.",
        "reason_pt": "Pareamento clínico-etário plausível.",
    }


def classify_chapter_v_subgroup(code: str) -> Optional[str]:
    """Classify a Chapter V ICD-10 code into one of the three mutually exclusive subgroups."""
    clean = normalize_icd10_code(code)
    if not is_chapter_v_code(clean):
        return None
    if clean.startswith(("F32", "F33")):
        return "depressive_episodes"
    if clean.startswith(("F30", "F31", "F34", "F38", "F39")):
        return "mood_disorders"
    return "mental_behavioral_disorders"


def _row_unique_aih_key(df: pd.DataFrame) -> pd.Series:
    """Return per-row unique AIH identifier using N_AIH when available, else row index."""
    if "N_AIH" in df.columns:
        raw = df["N_AIH"].astype("string").str.strip().fillna("")
        fallback = pd.Series([f"ROW_{i}" for i in df.index], index=df.index, dtype="string")
        return raw.where(raw != "", fallback)
    return pd.Series([f"ROW_{i}" for i in df.index], index=df.index, dtype="string")


def _normalized_age_label(row: pd.Series) -> str:
    """Return validated age stratum or explicit missing/unclassifiable bucket."""
    valid_labels = {en for en, _ in AGE_STRATA_ORDER}
    faixa = str(row.get("FAIXA_ETARIA", "") or "").strip()
    if faixa in valid_labels:
        return faixa
    return UNCLASSIFIED_AGE_KEY


def _extract_row_secondary_codes(
    row: pd.Series,
    active_cols: Sequence[str],
) -> List[Tuple[str, str]]:
    """Extract normalized non-empty secondary/associated ICD-10 codes paired with column name."""
    results: List[Tuple[str, str]] = []
    for col in active_cols:
        code = normalize_icd10_code(row.get(col))
        if code:
            results.append((col, code))
    return results


def _compute_los_stats(series: pd.Series) -> Dict[str, Any]:
    """Compute transparent length-of-stay descriptive statistics without hiding zeros or outliers."""
    total_records = int(len(series))
    numeric = pd.to_numeric(series, errors="coerce") if series is not None else pd.Series(dtype="float64")
    # Negative values cannot represent valid administrative length of stay; retain count cleanly.
    valid = numeric[numeric.notna() & (numeric >= 0)]
    valid_n = int(len(valid))
    invalid_n = total_records - valid_n
    zero_n = int((valid == 0).sum()) if valid_n else 0

    if valid_n == 0:
        return {
            "aih_count": total_records,
            "valid_los_count": 0,
            "missing_or_invalid_los_count": invalid_n,
            "zero_day_los_count": 0,
            "total_days": 0,
            "mean_days": None,
            "median_days": None,
            "min_days": None,
            "max_days": None,
            "std_days": None,
        }

    std_val = round(float(valid.std(ddof=1)), 2) if valid_n >= 2 else None
    return {
        "aih_count": total_records,
        "valid_los_count": valid_n,
        "missing_or_invalid_los_count": invalid_n,
        "zero_day_los_count": zero_n,
        "total_days": int(round(float(valid.sum()))) if float(valid.sum()).is_integer() else round(float(valid.sum()), 2),
        "mean_days": round(float(valid.mean()), 2),
        "median_days": round(float(valid.median()), 2),
        "min_days": round(float(valid.min()), 2) if not float(valid.min()).is_integer() else int(valid.min()),
        "max_days": round(float(valid.max()), 2) if not float(valid.max()).is_integer() else int(valid.max()),
        "std_days": std_val,
    }


def _age_distribution_dict(df_subset: pd.DataFrame) -> List[Dict[str, Any]]:
    """Summarize age strata counts with zero-count preservation and missing-age bucket."""
    total = int(len(df_subset))
    age_series = df_subset.apply(_normalized_age_label, axis=1) if not df_subset.empty else pd.Series(dtype="string")
    counts = age_series.value_counts().to_dict() if not df_subset.empty else {}
    rows: List[Dict[str, Any]] = []
    for label_en, label_pt in AGE_STRATA_ORDER:
        cnt = int(counts.get(label_en, 0))
        rows.append(
            {
                "labelEn": label_en,
                "labelPt": label_pt,
                "count": cnt,
                "pct": round((cnt / total) * 100.0, 1) if total > 0 else 0.0,
            }
        )
    unclass_cnt = int(counts.get(UNCLASSIFIED_AGE_KEY, 0))
    if unclass_cnt > 0:
        rows.append(
            {
                "labelEn": UNCLASSIFIED_AGE_KEY,
                "labelPt": UNCLASSIFIED_AGE_PT,
                "count": unclass_cnt,
                "pct": round((unclass_cnt / total) * 100.0, 1) if total > 0 else 0.0,
            }
        )
    return rows


def analyze_chapter_v_by_age(df: pd.DataFrame) -> Dict[str, Any]:
    """1.1 Cross-tabulate accepted Chapter V primary AIHs across normalized age strata."""
    work = df.copy()
    work["_DIAG_NORM"] = work["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in work.columns else ""
    work["_CAPV_SUBGROUP"] = work["_DIAG_NORM"].apply(classify_chapter_v_subgroup)
    work["_AGE_STRATUM"] = work.apply(_normalized_age_label, axis=1)

    chapv_df = work[work["_CAPV_SUBGROUP"].notna()].copy()
    total_chapv = int(len(chapv_df))
    age_buckets = list(AGE_STRATA_ORDER) + [(UNCLASSIFIED_AGE_KEY, UNCLASSIFIED_AGE_PT)]

    matrix: List[Dict[str, Any]] = []
    drilldown: List[Dict[str, Any]] = []

    for sub_key, sub_en, sub_pt in CHAPTER_V_SUBGROUPS:
        sub_df = chapv_df[chapv_df["_CAPV_SUBGROUP"] == sub_key]
        sub_total = int(len(sub_df))
        age_counts = sub_df["_AGE_STRATUM"].value_counts().to_dict()

        cells: List[Dict[str, Any]] = []
        for a_en, a_pt in age_buckets:
            cnt = int(age_counts.get(a_en, 0))
            if a_en == UNCLASSIFIED_AGE_KEY and cnt == 0:
                continue
            pct_sub = round((cnt / sub_total) * 100.0, 1) if sub_total > 0 else 0.0
            pct_all = round((cnt / total_chapv) * 100.0, 1) if total_chapv > 0 else 0.0
            cell = {
                "ageEn": a_en,
                "agePt": a_pt,
                "count": cnt,
                "pctWithinSubgroup": pct_sub,
                "pctWithinChapterV": pct_all,
            }
            cells.append(cell)
            if cnt > 0:
                drilldown.append(
                    {
                        "subgroupKey": sub_key,
                        "subgroupEn": sub_en,
                        "subgroupPt": sub_pt,
                        "ageEn": a_en,
                        "agePt": a_pt,
                        "aihCount": cnt,
                        "pctWithinSubgroup": pct_sub,
                    }
                )

        matrix.append(
            {
                "subgroupKey": sub_key,
                "labelEn": sub_en,
                "labelPt": sub_pt,
                "total": sub_total,
                "pctOfChapterV": round((sub_total / total_chapv) * 100.0, 1) if total_chapv > 0 else 0.0,
                "ages": cells,
            }
        )

    age_totals: Dict[str, int] = {}
    for a_en, _ in AGE_STRATA_ORDER:
        age_totals[a_en] = int((chapv_df["_AGE_STRATUM"] == a_en).sum())
    missing_age_chapv = int((chapv_df["_AGE_STRATUM"] == UNCLASSIFIED_AGE_KEY).sum())

    reconciled = sum(row["total"] for row in matrix) == total_chapv

    return {
        "total_chapter_v_primary_aihs": total_chapv,
        "missing_or_invalid_age_count": missing_age_chapv,
        "age_totals": age_totals,
        "subgroups": matrix,
        "drilldown_rows": drilldown,
        "reconciled": reconciled,
    }


def analyze_secondary_chapter_v(df: pd.DataFrame) -> Dict[str, Any]:
    """1.2 Identify accepted non-Chapter-V AIHs containing secondary Chapter V diagnoses."""
    work = df.copy()
    work["_AIH_ID"] = _row_unique_aih_key(work)
    work["_DIAG_NORM"] = work["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in work.columns else ""
    work["_IS_PRIMARY_CAPV"] = work["_DIAG_NORM"].apply(is_chapter_v_code)
    work["_AGE_STRATUM"] = work.apply(_normalized_age_label, axis=1)

    available_active_cols = [c for c in ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS if c in work.columns]
    diag_secun_present = "DIAG_SECUN" in work.columns
    diag_secun_non_zero = (
        int(work["DIAG_SECUN"].apply(normalize_icd10_code).ne("").sum())
        if diag_secun_present
        else 0
    )
    if diag_secun_non_zero > 0:
        available_active_cols.append("DIAG_SECUN")

    remaining = work[~work["_IS_PRIMARY_CAPV"]].copy()
    total_remaining = int(len(remaining))

    secondary_chapv_indices: List[Any] = []
    secondary_non_chapv_indices: List[Any] = []
    no_secondary_indices: List[Any] = []
    unavailable_indices: List[Any] = []

    subgroup_aih_sets: Dict[str, set] = {k: set() for k, _, _ in CHAPTER_V_SUBGROUPS}
    detail_counts: Dict[Tuple[str, str, str], int] = {}
    all_sec_chapv_aih_records: List[Dict[str, Any]] = []

    if not available_active_cols:
        unavailable_indices = list(remaining.index)
    else:
        for idx, row in remaining.iterrows():
            sec_pairs = _extract_row_secondary_codes(row, available_active_cols)
            if not sec_pairs:
                no_secondary_indices.append(idx)
                continue

            chapv_hits = [(col, code) for col, code in sec_pairs if is_chapter_v_code(code)]
            if not chapv_hits:
                secondary_non_chapv_indices.append(idx)
                continue

            secondary_chapv_indices.append(idx)
            aih_id = str(row["_AIH_ID"])
            prin_code = str(row["_DIAG_NORM"])
            unique_codes = sorted({code for _, code in chapv_hits})
            subgroups_for_row: List[str] = []
            for code in unique_codes:
                sub = classify_chapter_v_subgroup(code) or "mental_behavioral_disorders"
                subgroup_aih_sets[sub].add(aih_id)
                key = (prin_code, code, sub)
                detail_counts[key] = detail_counts.get(key, 0) + 1
                subgroups_for_row.append(sub)

            all_sec_chapv_aih_records.append(
                {
                    "n_aih": aih_id,
                    "diag_princ": prin_code,
                    "secondary_chapv_codes": [code for _, code in chapv_hits],
                    "all_secondary_codes": [code for _, code in sec_pairs],
                    "subgroups": sorted(set(subgroups_for_row)),
                    "age_stratum": str(row["_AGE_STRATUM"]),
                }
            )

    sec_chapv_df = remaining.loc[secondary_chapv_indices]
    subgroup_dist = [
        {
            "subgroupKey": sub_key,
            "labelEn": sub_en,
            "labelPt": sub_pt,
            "uniqueAihCount": len(subgroup_aih_sets[sub_key]),
        }
        for sub_key, sub_en, sub_pt in CHAPTER_V_SUBGROUPS
    ]

    sub_label_map = {k: (en, pt) for k, en, pt in CHAPTER_V_SUBGROUPS}
    detail_rows = [
        {
            "diagPrinc": prin,
            "secondaryCode": sec_code,
            "subgroupKey": sub_k,
            "subgroupEn": sub_label_map[sub_k][0],
            "subgroupPt": sub_label_map[sub_k][1],
            "aihCount": cnt,
        }
        for (prin, sec_code, sub_k), cnt in sorted(detail_counts.items(), key=lambda x: (-x[1], x[0]))
    ]

    # Also check how many primary Chapter V AIHs carry extra secondary Chapter V codes (overlap transparency)
    primary_chapv_with_sec = 0
    if available_active_cols:
        for _, row in work[work["_IS_PRIMARY_CAPV"]].iterrows():
            sec_pairs = _extract_row_secondary_codes(row, available_active_cols)
            if any(is_chapter_v_code(code) for _, code in sec_pairs):
                primary_chapv_with_sec += 1

    primary_count = int(work["_IS_PRIMARY_CAPV"].sum())
    secondary_unique_count = len(secondary_chapv_indices)

    return {
        "schema_columns_inspected": available_active_cols,
        "diag_secun_present": diag_secun_present,
        "diag_secun_non_zero_count": diag_secun_non_zero,
        "total_accepted_aihs": int(len(work)),
        "total_non_chapter_v_primary_aihs": total_remaining,
        "secondary_chapter_v_aih_count": secondary_unique_count,
        "secondary_non_chapter_v_count": len(secondary_non_chapv_indices),
        "no_secondary_recorded_count": len(no_secondary_indices),
        "unavailable_secondary_schema_count": len(unavailable_indices),
        "primary_chapter_v_with_secondary_chapter_v": primary_chapv_with_sec,
        "subgroup_distribution": subgroup_dist,
        "detail_rows": detail_rows,
        "age_distribution": _age_distribution_dict(sec_chapv_df),
        "principal_vs_secondary_comparison": {
            "principal_chapter_v": primary_count,
            "secondary_chapter_v_only": secondary_unique_count,
            "any_chapter_v_unique_aihs": primary_count + secondary_unique_count,
        },
        "reconciled_remaining_partition": (
            secondary_unique_count
            + len(secondary_non_chapv_indices)
            + len(no_secondary_indices)
            + len(unavailable_indices)
            == total_remaining
        ),
        "_matched_indices": secondary_chapv_indices,
    }


def _active_diag_columns(df: pd.DataFrame) -> List[str]:
    """Return all available secondary & associated ICD-10 columns present in DataFrame."""
    cols = [c for c in ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS if c in df.columns]
    if "DIAG_SECUN" in df.columns and "DIAG_SECUN" not in cols:
        cols.append("DIAG_SECUN")
    return cols


def _format_nasc_ym(value: object) -> Optional[str]:
    """Mask birth date strictly to YYYY-MM for LGPD-safe public reporting."""
    if value is None or pd.isna(value):
        return None
    digits = re.sub(r"\D", "", str(value).strip())
    if len(digits) >= 6:
        return f"{digits[:4]}-{digits[4:6]}"
    return None


def _lookup_source_meta(competency: str, raw_dir: Optional[Path]) -> Tuple[Optional[str], Optional[str]]:
    """Resolve raw .dbc filename and SHA-256 prefix from .meta.json when available locally."""
    if not raw_dir or not competency:
        return None, None
    comp = str(competency).strip()
    m = re.match(r"^(\d{4})-(\d{2})$", comp)
    if not m or not Path(raw_dir).exists():
        return None, None
    yy, mm = m.group(1)[2:], m.group(2)
    candidates = sorted(Path(raw_dir).glob(f"RD*{yy}{mm}.dbc.meta.json"))
    if not candidates:
        fallback_dbc = f"RDMG{yy}{mm}.dbc"
        return fallback_dbc, None
    meta_path = candidates[0]
    source_name = meta_path.name.replace(".meta.json", "")
    try:
        payload = json.loads(meta_path.read_text(encoding="utf-8"))
        sha = str(payload.get("sha256") or "")
        return source_name, (sha[:16] if sha else None)
    except (OSError, json.JSONDecodeError):
        return source_name, None


def _clean_str_field(value: object) -> Optional[str]:
    """Normalize optional administrative string field, returning None if empty/nan."""
    if value is None or pd.isna(value):
        return None
    text = str(value).strip()
    if text.lower() in {"", "nan", "none", "<na>"}:
        return None
    return text


def _resolve_competency(row: pd.Series) -> str:
    """Resolve competency string (YYYY-MM) from COMPETENCIA, _COMPETENCY, or ANO_CMPT/MES_CMPT."""
    for col in ("COMPETENCIA", "_COMPETENCY"):
        val = _clean_str_field(row.get(col))
        if val and val.lower() != "unknown":
            return val
    ano = _clean_str_field(row.get("ANO_CMPT"))
    mes = _clean_str_field(row.get("MES_CMPT"))
    if ano and mes and ano.isdigit() and mes.isdigit():
        return f"{int(ano):04d}-{int(mes):02d}"
    return "unknown"


def _safe_dias_perm(value: object) -> Optional[Any]:
    """Convert numeric DIAS_PERM cleanly to int/float or None."""
    num = pd.to_numeric(value, errors="coerce")
    if pd.isna(num):
        return None
    f_val = float(num)
    return int(f_val) if f_val.is_integer() else round(f_val, 2)


def analyze_clinical_plausibility(
    df: pd.DataFrame,
    raw_dir: Optional[Path] = Path("data/raw/sihsus"),
) -> Dict[str, Any]:
    """Audit clinical-age plausibility across all accepted AIHs with LGPD-safe evidence records."""
    diag_cols = _active_diag_columns(df)
    total_aihs = int(len(df))
    anomaly_indices: List[Any] = []
    review_indices: List[Any] = []
    row_flags: Dict[Any, Dict[str, str]] = {}

    chapv_raw = 0
    chapv_plausible = 0
    chapv_excl_review = 0
    chapv_anomaly = 0
    chapv_review = 0

    dep_raw = 0
    dep_plausible = 0
    dep_anomaly = 0
    dep_review = 0

    sh_raw = 0
    sh_plausible = 0
    sh_excl_review = 0
    sh_anomaly = 0
    sh_review = 0

    raw_flagged_items: List[Tuple[str, float, str, Any, Dict[str, str], List[Tuple[str, str]]]] = []

    for idx, row in df.iterrows():
        eval_res = evaluate_clinical_plausibility(row, diag_cols=diag_cols)
        flag = eval_res["flag"]
        row_flags[idx] = eval_res

        prin_code = normalize_icd10_code(row.get("DIAG_PRINC"))
        sec_pairs = _extract_row_secondary_codes(row, [c for c in diag_cols if c != "DIAG_PRINC"])
        all_codes = ([prin_code] if prin_code else []) + [code for _, code in sec_pairs]

        is_capv = is_chapter_v_code(prin_code)
        is_dep = classify_chapter_v_subgroup(prin_code) == "depressive_episodes"
        is_sh = any(is_self_harm_code(code) for code in all_codes)

        if is_capv:
            chapv_raw += 1
        if is_dep:
            dep_raw += 1
        if is_sh:
            sh_raw += 1

        if flag == "AGE_CLINICAL_ANOMALY":
            anomaly_indices.append(idx)
            if is_capv:
                chapv_anomaly += 1
            if is_dep:
                dep_anomaly += 1
            if is_sh:
                sh_anomaly += 1
        elif flag == "AGE_REVIEW_REQUIRED":
            review_indices.append(idx)
            if is_capv:
                chapv_review += 1
                chapv_plausible += 1
            if is_dep:
                dep_review += 1
                dep_plausible += 1
            if is_sh:
                sh_review += 1
                sh_plausible += 1
        else:
            if is_capv:
                chapv_plausible += 1
                chapv_excl_review += 1
            if is_dep:
                dep_plausible += 1
            if is_sh:
                sh_plausible += 1
                sh_excl_review += 1

        if flag != "PLAUSIBLE":
            comp = _resolve_competency(row)
            age_num = _resolve_numeric_age(row)
            raw_flagged_items.append(
                (comp, age_num if age_num is not None else -1.0, prin_code, idx, eval_res, sec_pairs)
            )

    raw_flagged_items.sort(key=lambda item: (item[0], item[1], item[2]))
    flagged_records: List[Dict[str, Any]] = []
    alert_id_by_idx: Dict[Any, str] = {}

    for seq, (comp, _, prin_code, idx, eval_res, sec_pairs) in enumerate(raw_flagged_items, start=1):
        row = df.loc[idx]
        alert_id = f"ALERT-{seq:02d}"
        anchor_id = f"alert-{seq:02d}"
        alert_id_by_idx[idx] = alert_id
        src_file, sha_prefix = _lookup_source_meta(comp, raw_dir)
        age_num = _resolve_numeric_age(row)
        flag = eval_res["flag"]
        cli_cmd = (
            f"python -m acquisition.cli audit-plausibility --competency {comp} --flag {flag}"
            if comp
            else f"python -m acquisition.cli audit-plausibility --flag {flag}"
        )

        # Strictly exclude N_AIH, full NASC (YYYYMMDD), CEP, and CPF_AUT in public records.
        flagged_records.append(
            {
                "alertId": alert_id,
                "anchorId": anchor_id,
                "flag": flag,
                "severity": eval_res["severity"],
                "ruleId": eval_res["rule_id"],
                "reasonEn": eval_res["reason_en"],
                "reasonPt": eval_res["reason_pt"],
                "competency": comp or "unknown",
                "sourceFile": src_file,
                "sourceSha256Prefix": sha_prefix,
                "municRes": _clean_str_field(row.get("MUNIC_RES")),
                "municMov": _clean_str_field(row.get("MUNIC_MOV")),
                "codIdade": _clean_str_field(row.get("COD_IDADE")),
                "idadeRaw": _clean_str_field(row.get("IDADE")),
                "idadeAnos": age_num,
                "ageStratum": _normalized_age_label(row),
                "nascYm": _format_nasc_ym(row.get("NASC")),
                "sexo": _clean_str_field(row.get("SEXO")),
                "diagPrinc": prin_code,
                "secondaryDiagnoses": [{"column": col, "code": code} for col, code in sec_pairs],
                "espec": _clean_str_field(row.get("ESPEC")),
                "procRea": _clean_str_field(row.get("PROC_REA")),
                "diasPerm": _safe_dias_perm(row.get("DIAS_PERM")),
                "ident": _clean_str_field(row.get("IDENT")),
                "cobranca": _clean_str_field(row.get("COBRANCA")),
                "cnes": _clean_str_field(row.get("CNES")),
                "githubAuditUrl": f"{REPO_BLOB_BASE_URL}/docs/clinical_plausibility_audit_2024.md#{anchor_id}",
                "localCliCommand": cli_cmd,
            }
        )

    flagged_indices = [item[3] for item in raw_flagged_items]
    total_flagged = len(flagged_indices)

    return {
        "total_accepted_aihs": total_aihs,
        "plausible_count": total_aihs - total_flagged,
        "anomaly_count": len(anomaly_indices),
        "review_required_count": len(review_indices),
        "total_flagged_count": total_flagged,
        "sensitivity_summary": {
            "chapter_v_raw": chapv_raw,
            "chapter_v_plausible_only": chapv_plausible,
            "chapter_v_excluding_review": chapv_excl_review,
            "chapter_v_flagged_anomaly": chapv_anomaly,
            "chapter_v_flagged_review": chapv_review,
            "depressive_raw": dep_raw,
            "depressive_plausible_only": dep_plausible,
            "depressive_flagged_anomaly": dep_anomaly,
            "depressive_flagged_review": dep_review,
            "self_harm_raw": sh_raw,
            "self_harm_plausible_only": sh_plausible,
            "self_harm_excluding_review": sh_excl_review,
            "self_harm_flagged_anomaly": sh_anomaly,
            "self_harm_flagged_review": sh_review,
        },
        "flagged_records": flagged_records,
        "_flagged_indices": flagged_indices,
        "_row_flags": row_flags,
        "_alert_id_by_idx": alert_id_by_idx,
    }


def analyze_self_harm_x60_x84(
    df: pd.DataFrame,
    plausibility_info: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """1.3 Independent dimension for ICD-10 X60–X84 with Chapter V association & bidirectional cross-check."""
    work = df.copy()
    work["_AIH_ID"] = _row_unique_aih_key(work)
    work["_DIAG_NORM"] = work["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in work.columns else ""
    work["_AGE_STRATUM"] = work.apply(_normalized_age_label, axis=1)

    available_sec_cols = [c for c in ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS if c in work.columns]
    if "DIAG_SECUN" in work.columns and work["DIAG_SECUN"].apply(normalize_icd10_code).ne("").any():
        available_sec_cols.append("DIAG_SECUN")
    has_secondary_schema = bool(available_sec_cols)
    tp_cols_present = [c for c in TPDISEC_COLUMNS if c in work.columns]
    columns_scanned = (["DIAG_PRINC"] if "DIAG_PRINC" in work.columns else []) + available_sec_cols

    row_flags = (plausibility_info or {}).get("_row_flags") or {}
    alert_map = (plausibility_info or {}).get("_alert_id_by_idx") or {}

    group_a_indices: List[Any] = []
    group_b_indices: List[Any] = []
    group_c_indices: List[Any] = []
    detail_rows: List[Dict[str, Any]] = []
    position_counts = {"principal": 0, "secondary": 0, "associated": 0}

    via1_capv_x_ids: set = set()
    via1_capv_y_ids: set = set()
    via1_capv_t_ids: set = set()
    via2_non_capv_x_and_f_sec_ids: set = set()
    via2_prin_x_and_f_sec_ids: set = set()

    for idx, row in work.iterrows():
        aih_id = str(row["_AIH_ID"])
        prin_code = str(row["_DIAG_NORM"])
        sec_pairs = _extract_row_secondary_codes(row, available_sec_cols) if has_secondary_schema else []
        sec_codes = [code for _, code in sec_pairs]
        prin_is_capv = is_chapter_v_code(prin_code)

        if prin_is_capv:
            if any(is_self_harm_code(code) for code in sec_codes):
                via1_capv_x_ids.add(aih_id)
            if any(is_undetermined_intent_code(code) for code in sec_codes):
                via1_capv_y_ids.add(aih_id)
            if any(is_drug_poisoning_code(code) for code in sec_codes):
                via1_capv_t_ids.add(aih_id)

        x_positions: List[str] = []
        x_codes: List[str] = []
        prin_is_x = is_self_harm_code(prin_code)
        if prin_is_x:
            x_positions.append("principal")
            x_codes.append(prin_code)
            position_counts["principal"] += 1

        sec_x_hits = False
        assoc_x_hits = False
        for col, code in sec_pairs:
            if is_self_harm_code(code):
                x_codes.append(code)
                if col in ASSOCIATED_DIAG_COLUMNS:
                    assoc_x_hits = True
                else:
                    sec_x_hits = True

        if sec_x_hits:
            x_positions.append("secondary")
            position_counts["secondary"] += 1
        if assoc_x_hits:
            x_positions.append("associated")
            position_counts["associated"] += 1

        if not x_codes:
            continue

        sec_has_capv = any(is_chapter_v_code(code) for code in sec_codes)
        has_chapter_v = prin_is_capv or sec_has_capv

        if not prin_is_capv and not prin_is_x and sec_x_hits and sec_has_capv:
            via2_non_capv_x_and_f_sec_ids.add(aih_id)
        if prin_is_x and sec_has_capv:
            via2_prin_x_and_f_sec_ids.add(aih_id)

        # Insufficient information: e.g. X60-X84 is principal diagnosis without any secondary columns in source
        insufficient_info = (not has_chapter_v) and (not has_secondary_schema)

        if has_chapter_v:
            group_code = "A"
            group_a_indices.append(idx)
        elif insufficient_info:
            group_code = "C"
            group_c_indices.append(idx)
        else:
            group_code = "B"
            group_b_indices.append(idx)

        tp_vals: List[Dict[str, str]] = []
        for tcol in tp_cols_present:
            tval = _clean_str_field(row.get(tcol))
            if tval and tval != "0":
                tp_vals.append({"column": tcol, "value": tval})

        p_info = row_flags.get(idx) or evaluate_clinical_plausibility(row, diag_cols=available_sec_cols)
        dp_val = _safe_dias_perm(row.get("DIAS_PERM")) if "DIAS_PERM" in work.columns else None
        detail_rows.append(
            {
                "nAih": aih_id,
                "group": group_code,
                "competency": _resolve_competency(row),
                "ageStratum": str(row["_AGE_STRATUM"]),
                "idadeAnos": _resolve_numeric_age(row),
                "diagPrinc": prin_code,
                "secondaryDiagnoses": sec_codes,
                "secondaryPositions": [{"column": col, "code": code} for col, code in sec_pairs],
                "tpdisecValues": tp_vals,
                "x60X84Codes": sorted(set(x_codes)),
                "positions": x_positions,
                "diasPerm": dp_val,
                "hasChapterVAssociation": has_chapter_v,
                "plausibilityFlag": p_info["flag"],
                "plausibilityRuleId": p_info["rule_id"],
                "alertId": alert_map.get(idx),
            }
        )

    matched_indices = group_a_indices + group_b_indices + group_c_indices
    matched_df = work.loc[matched_indices]
    linked_unique_ids = via1_capv_x_ids | via2_non_capv_x_and_f_sec_ids | via2_prin_x_and_f_sec_ids
    # Account also for any associated-col X60-X84 + secondary Cap V overlap inside Group A.
    group_a_aih_ids = {str(work.loc[i, "_AIH_ID"]) for i in group_a_indices}
    linked_total = len(group_a_aih_ids)

    cross_check = {
        "columns_scanned": columns_scanned,
        "via1_primary_capv_with_secondary_x60_x84": len(via1_capv_x_ids),
        "via1_primary_capv_with_secondary_y10_y34": len(via1_capv_y_ids),
        "via1_primary_capv_with_secondary_t36_t50": len(via1_capv_t_ids),
        "via2_non_capv_primary_with_x60_x84_and_capv_secondary": len(via2_non_capv_x_and_f_sec_ids),
        "via2_principal_x60_x84_with_capv_secondary": len(via2_prin_x_and_f_sec_ids),
        "via2_non_capv_x_and_f_union_count": len(linked_unique_ids),
        "total_x60_x84_linked_to_capv_unique_aihs": linked_total,
        "recheck_partition_consistent": (
            len(group_a_indices) + len(group_b_indices) + len(group_c_indices) == len(matched_indices)
            and linked_total == len(group_a_indices)
        ),
    }

    return {
        "total_self_harm_aihs": len(matched_indices),
        "secondary_schema_available": has_secondary_schema,
        "groups": [
            {
                "group": "A",
                "labelEn": "X60–X84 with associated Chapter V diagnosis",
                "labelPt": "X60–X84 com diagnóstico associado do Cap. V",
                "count": len(group_a_indices),
            },
            {
                "group": "B",
                "labelEn": "X60–X84 without identified Chapter V diagnosis",
                "labelPt": "X60–X84 sem diagnóstico identificado do Cap. V",
                "count": len(group_b_indices),
            },
            {
                "group": "C",
                "labelEn": "X60–X84 with insufficient diagnostic information",
                "labelPt": "X60–X84 com informação diagnóstica insuficiente",
                "count": len(group_c_indices),
            },
        ],
        "position_counts": position_counts,
        "cross_check": cross_check,
        "age_distribution": _age_distribution_dict(matched_df),
        "detail_rows": detail_rows,
        "_group_a_indices": group_a_indices,
        "_group_b_indices": group_b_indices,
        "_group_c_indices": group_c_indices,
        "_all_indices": matched_indices,
    }


def analyze_secondary_surveillance(
    df: pd.DataFrame,
    plausibility_info: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """Audit DIAGSEC1..9 completeness and monitor independent Y10–Y34 & T36–T50 cohorts."""
    total_aihs = int(len(df))
    work = df.copy()
    work["_DIAG_NORM"] = work["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in work.columns else ""
    work["_AGE_STRATUM"] = work.apply(_normalized_age_label, axis=1)

    diagsec_1 = "DIAGSEC1" if "DIAGSEC1" in work.columns else None
    diagsec_2_to_9 = [f"DIAGSEC{i}" for i in range(2, 10) if f"DIAGSEC{i}" in work.columns]
    assoc_cols = [c for c in ASSOCIATED_DIAG_COLUMNS if c in work.columns]
    all_sec_cols = _active_diag_columns(work)

    row_flags = (plausibility_info or {}).get("_row_flags") or {}
    alert_map = (plausibility_info or {}).get("_alert_id_by_idx") or {}

    if diagsec_1:
        ds1_non_empty = work[diagsec_1].apply(normalize_icd10_code).ne("")
        diagsec1_filled = int(ds1_non_empty.sum())
    else:
        ds1_non_empty = pd.Series(False, index=work.index)
        diagsec1_filled = 0

    ds2_9_any = pd.Series(False, index=work.index)
    for col in diagsec_2_to_9:
        ds2_9_any |= work[col].apply(normalize_icd10_code).ne("")
    diagsec2_to_9_filled = int(ds2_9_any.sum())

    assoc_any = pd.Series(False, index=work.index)
    for col in assoc_cols:
        assoc_any |= work[col].apply(normalize_icd10_code).ne("")
    associated_cols_filled = int(assoc_any.sum())

    any_sec = ds1_non_empty | ds2_9_any | assoc_any
    if "DIAG_SECUN" in work.columns:
        any_sec |= work["DIAG_SECUN"].apply(normalize_icd10_code).ne("")

    is_st = work["_DIAG_NORM"].str.match(r"^[ST]", na=False)
    is_capv = work["_DIAG_NORM"].apply(is_chapter_v_code)
    is_other = (~is_st) & (~is_capv)

    st_total = int(is_st.sum())
    st_with_ds1 = int((is_st & ds1_non_empty).sum())
    capv_total = int(is_capv.sum())
    capv_with_any_sec = int((is_capv & any_sec).sum())
    other_total = int(is_other.sum())
    other_with_any_sec = int((is_other & any_sec).sum())

    diagsec_completeness = {
        "total_aihs": total_aihs,
        "diagsec1_filled": diagsec1_filled,
        "diagsec1_pct": round((diagsec1_filled / total_aihs) * 100.0, 1) if total_aihs else 0.0,
        "diagsec2_to_9_filled": diagsec2_to_9_filled,
        "diagsec2_to_9_pct": round((diagsec2_to_9_filled / total_aihs) * 100.0, 1) if total_aihs else 0.0,
        "associated_cols_filled": associated_cols_filled,
        "st_primary_total": st_total,
        "st_primary_with_diagsec1": st_with_ds1,
        "st_primary_pct": round((st_with_ds1 / st_total) * 100.0, 1) if st_total else 0.0,
        "capv_primary_total": capv_total,
        "capv_primary_with_any_secondary": capv_with_any_sec,
        "capv_primary_pct": round((capv_with_any_sec / capv_total) * 100.0, 1) if capv_total else 0.0,
        "other_primary_total": other_total,
        "other_primary_with_any_secondary": other_with_any_sec,
        "other_primary_pct": round((other_with_any_sec / other_total) * 100.0, 1) if other_total else 0.0,
        "hospital_coding_limitation_detected": (diagsec1_filled > 0 and diagsec2_to_9_filled == 0),
    }

    y_indices: List[Any] = []
    y_detail_rows: List[Dict[str, Any]] = []
    t_indices: List[Any] = []
    t_detail_rows: List[Dict[str, Any]] = []
    t_ext_counts: Dict[str, int] = {
        "self_harm_x60_x84": 0,
        "undetermined_y10_y34": 0,
        "accidental_poisoning_x40_x49": 0,
        "other_external_v_y": 0,
        "none": 0,
    }
    animal_venom_t63_count = 0

    for idx, row in work.iterrows():
        prin_code = str(row["_DIAG_NORM"])
        sec_pairs = _extract_row_secondary_codes(row, all_sec_cols)
        sec_codes = [code for _, code in sec_pairs]
        all_codes = ([prin_code] if prin_code else []) + sec_codes
        has_capv = any(is_chapter_v_code(code) for code in all_codes)
        p_info = row_flags.get(idx) or evaluate_clinical_plausibility(row, diag_cols=all_sec_cols)

        if prin_code.startswith(ANIMAL_VENOM_PREFIX):
            animal_venom_t63_count += 1

        y_codes = sorted({code for code in all_codes if is_undetermined_intent_code(code)})
        if y_codes:
            y_indices.append(idx)
            y_detail_rows.append(
                {
                    "recordRef": f"UI-{len(y_detail_rows) + 1:02d}",
                    "competency": _resolve_competency(row),
                    "ageStratum": str(row["_AGE_STRATUM"]),
                    "idadeAnos": _resolve_numeric_age(row),
                    "diagPrinc": prin_code,
                    "y10Y34Codes": y_codes,
                    "secondaryDiagnoses": sec_codes,
                    "diasPerm": _safe_dias_perm(row.get("DIAS_PERM")) if "DIAS_PERM" in work.columns else None,
                    "hasChapterVAssociation": has_capv,
                    "plausibilityFlag": p_info["flag"],
                    "alertId": alert_map.get(idx),
                }
            )

        t_codes = [code for code in all_codes if is_drug_poisoning_code(code)]
        if t_codes:
            t_indices.append(idx)
            sec_ext_groups = [classify_external_cause_group(code) for code in sec_codes]
            if "self_harm_x60_x84" in sec_ext_groups:
                ext_group = "self_harm_x60_x84"
            elif "undetermined_y10_y34" in sec_ext_groups:
                ext_group = "undetermined_y10_y34"
            elif "accidental_poisoning_x40_x49" in sec_ext_groups:
                ext_group = "accidental_poisoning_x40_x49"
            elif "other_external_v_y" in sec_ext_groups:
                ext_group = "other_external_v_y"
            else:
                ext_group = "none"
            t_ext_counts[ext_group] = t_ext_counts.get(ext_group, 0) + 1
            t_detail_rows.append(
                {
                    "recordRef": f"DP-{len(t_detail_rows) + 1:02d}",
                    "competency": _resolve_competency(row),
                    "ageStratum": str(row["_AGE_STRATUM"]),
                    "idadeAnos": _resolve_numeric_age(row),
                    "diagPrinc": prin_code,
                    "t36T50Codes": sorted(set(t_codes)),
                    "secondaryDiagnoses": sec_codes,
                    "externalCauseGroup": ext_group,
                    "diasPerm": _safe_dias_perm(row.get("DIAS_PERM")) if "DIAS_PERM" in work.columns else None,
                    "plausibilityFlag": p_info["flag"],
                    "alertId": alert_map.get(idx),
                }
            )

    return {
        "diagsec_completeness": diagsec_completeness,
        "undetermined_intent_y10_y34": {
            "total_aihs": len(y_indices),
            "age_distribution": _age_distribution_dict(work.loc[y_indices]),
            "detail_rows": y_detail_rows,
        },
        "drug_poisoning_t36_t50": {
            "total_aihs": len(t_indices),
            "excluded_animal_venom_t63_count": animal_venom_t63_count,
            "age_distribution": _age_distribution_dict(work.loc[t_indices]),
            "by_external_cause": t_ext_counts,
            "detail_rows": t_detail_rows,
        },
        "_y_indices": y_indices,
        "_t_indices": t_indices,
    }


def build_research_explorer_records(
    df: pd.DataFrame,
    plausibility_info: Dict[str, Any],
    sec_info: Dict[str, Any],
    x_info: Dict[str, Any],
    surveillance_info: Dict[str, Any],
) -> List[Dict[str, Any]]:
    """Build compact deduplicated LGPD-safe explorer dataset for client-side multi-filter research."""
    if df is None or len(df) == 0:
        return []

    prin_norm = df["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in df.columns else pd.Series("", index=df.index)
    prin_capv_set = set(df.index[prin_norm.apply(is_chapter_v_code)])
    sec_capv_set = set(sec_info.get("_matched_indices", []))
    x_group_a_set = set(x_info.get("_group_a_indices", []))
    x_isolated_set = set(x_info.get("_group_b_indices", [])) | set(x_info.get("_group_c_indices", []))
    y_set = set(surveillance_info.get("_y_indices", []))
    t_set = set(surveillance_info.get("_t_indices", []))
    flagged_set = set(plausibility_info.get("_flagged_indices", []))

    target_union = prin_capv_set | sec_capv_set | x_group_a_set | x_isolated_set | y_set | t_set | flagged_set
    ordered_indices = [idx for idx in df.index if idx in target_union]

    all_sec_cols = _active_diag_columns(df)
    row_flags = plausibility_info.get("_row_flags") or {}
    alert_map = plausibility_info.get("_alert_id_by_idx") or {}

    records: List[Dict[str, Any]] = []
    for seq, idx in enumerate(ordered_indices, start=1):
        row = df.loc[idx]
        prin_code = normalize_icd10_code(row.get("DIAG_PRINC"))
        sec_pairs = _extract_row_secondary_codes(row, all_sec_cols)
        sec_codes = [code for _, code in sec_pairs]

        dims: List[str] = []
        if idx in prin_capv_set:
            dims.append("capv_primary")
        if idx in sec_capv_set:
            dims.append("capv_secondary")
        if idx in x_group_a_set:
            dims.append("x60_x84_linked_capv")
        if idx in x_isolated_set:
            dims.append("x60_x84_isolated")
        if idx in y_set:
            dims.append("y10_y34_undetermined")
        if idx in t_set:
            dims.append("t36_t50_drug_poisoning")

        p_info = row_flags.get(idx) or evaluate_clinical_plausibility(row, diag_cols=all_sec_cols)
        records.append(
            {
                "recordRef": f"EX-{seq:03d}",
                "competency": _resolve_competency(row),
                "dimensions": dims,
                "subgroupKey": classify_chapter_v_subgroup(prin_code),
                "ageStratum": _normalized_age_label(row),
                "idadeAnos": _resolve_numeric_age(row),
                "sexo": _clean_str_field(row.get("SEXO")),
                "diagPrinc": prin_code,
                "secondaryDiagnoses": sec_codes,
                "diasPerm": _safe_dias_perm(row.get("DIAS_PERM")) if "DIAS_PERM" in df.columns else None,
                "espec": _clean_str_field(row.get("ESPEC")),
                "plausibilityFlag": p_info["flag"],
                "alertId": alert_map.get(idx),
            }
        )
    return records


def analyze_length_of_stay(
    df: pd.DataFrame,
    sec_info: Dict[str, Any],
    x_info: Dict[str, Any],
) -> Dict[str, Any]:
    """2.1–2.2 Compute validated DIAS_PERM statistics by Chapter V subgroup and deduplicated cohorts."""
    has_dias_perm = "DIAS_PERM" in df.columns
    if not has_dias_perm:
        return {
            "dias_perm_available": False,
            "cohorts": {},
            "by_chapter_v_subgroup": [],
        }

    work = df.copy()
    work["_DIAG_NORM"] = work["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in work.columns else ""
    work["_CAPV_SUBGROUP"] = work["_DIAG_NORM"].apply(classify_chapter_v_subgroup)

    # Verify administrative consistency against (DT_SAIDA - DT_INTER).days when both exist
    date_diff_mismatches = 0
    if {"DT_INTER", "DT_SAIDA"}.issubset(work.columns):
        dt_i = pd.to_datetime(work["DT_INTER"], errors="coerce")
        dt_s = pd.to_datetime(work["DT_SAIDA"], errors="coerce")
        dp = pd.to_numeric(work["DIAS_PERM"], errors="coerce")
        both_ok = dt_i.notna() & dt_s.notna() & dp.notna()
        date_diff_mismatches = int(((dt_s[both_ok] - dt_i[both_ok]).dt.days != dp[both_ok]).sum())

    subgroup_rows: List[Dict[str, Any]] = []
    for sub_key, sub_en, sub_pt in CHAPTER_V_SUBGROUPS:
        sub_df = work[work["_CAPV_SUBGROUP"] == sub_key]
        stats = _compute_los_stats(sub_df["DIAS_PERM"])
        subgroup_rows.append(
            {
                "subgroupKey": sub_key,
                "labelEn": sub_en,
                "labelPt": sub_pt,
                **stats,
            }
        )

    prin_capv_idx = list(work[work["_CAPV_SUBGROUP"].notna()].index)
    sec_capv_idx = list(sec_info.get("_matched_indices", []))
    any_capv_idx = sorted(set(prin_capv_idx) | set(sec_capv_idx), key=lambda x: work.index.get_loc(x))
    x_with_capv_idx = list(x_info.get("_group_a_indices", []))
    x_without_capv_idx = list(x_info.get("_group_b_indices", []))
    all_x_idx = set(x_info.get("_all_indices", []))
    remaining_other_idx = [idx for idx in work.index if idx not in set(any_capv_idx) and idx not in all_x_idx]

    cohorts = {
        "principal_chapter_v": {
            "labelEn": "Principal Chapter V diagnosis (F00–F99)",
            "labelPt": "Diagnóstico principal no Cap. V (F00–F99)",
            **_compute_los_stats(work.loc[prin_capv_idx, "DIAS_PERM"]),
        },
        "secondary_chapter_v": {
            "labelEn": "Secondary Chapter V diagnosis (non-primary)",
            "labelPt": "Diagnóstico secundário no Cap. V (não principal)",
            **_compute_los_stats(work.loc[sec_capv_idx, "DIAS_PERM"]),
        },
        "any_chapter_v_unique": {
            "labelEn": "Any Chapter V diagnosis (deduplicated AIHs)",
            "labelPt": "Qualquer diagnóstico no Cap. V (AIHs únicas)",
            **_compute_los_stats(work.loc[any_capv_idx, "DIAS_PERM"]),
        },
        "self_harm_with_chapter_v": {
            "labelEn": "X60–X84 with Chapter V association",
            "labelPt": "X60–X84 com associação ao Cap. V",
            **_compute_los_stats(work.loc[x_with_capv_idx, "DIAS_PERM"]),
        },
        "self_harm_without_chapter_v": {
            "labelEn": "X60–X84 without Chapter V association",
            "labelPt": "X60–X84 sem associação ao Cap. V",
            **_compute_los_stats(work.loc[x_without_capv_idx, "DIAS_PERM"]),
        },
        "remaining_non_chapv_non_x": {
            "labelEn": "Other pediatric accepted AIHs",
            "labelPt": "Demais AIHs pediátricas aceitas",
            **_compute_los_stats(work.loc[remaining_other_idx, "DIAS_PERM"]),
        },
        "all_accepted_aihs": {
            "labelEn": "All accepted inpatient AIHs (benchmark)",
            "labelPt": "Todas as AIHs hospitalares aceitas (referência)",
            **_compute_los_stats(work["DIAS_PERM"]),
        },
    }

    return {
        "dias_perm_available": True,
        "dt_diff_mismatch_count": date_diff_mismatches,
        "by_chapter_v_subgroup": subgroup_rows,
        "cohorts": cohorts,
    }


def _sex_breakdown(df_sub: pd.DataFrame) -> Dict[str, Any]:
    """Summarize SIH/SUS sex counts (1=Male, 3=Female) cleanly."""
    total = int(len(df_sub))
    if total == 0 or "SEXO" not in df_sub.columns:
        return {"total": total, "male": 0, "female": 0, "other": total, "male_pct": 0.0, "female_pct": 0.0}
    sx = df_sub["SEXO"].fillna("").astype(str).str.strip()
    male = int((sx == "1").sum())
    female = int((sx == "3").sum())
    other = total - male - female
    return {
        "total": total,
        "male": male,
        "female": female,
        "other": other,
        "male_pct": round((male / total) * 100.0, 1),
        "female_pct": round((female / total) * 100.0, 1),
    }


def _los_bucket_breakdown(df_sub: pd.DataFrame) -> List[Dict[str, Any]]:
    """Classify DIAS_PERM into clinical stay-duration buckets."""
    specs = [
        ("0d", "0 days (same-day)", "0 dias (mesmo dia)"),
        ("1-3d", "1–3 days", "1–3 dias"),
        ("4-7d", "4–7 days", "4–7 dias"),
        ("8-14d", "8–14 days", "8–14 dias"),
        ("15+d", "15+ days", "15+ dias"),
    ]
    total = int(len(df_sub))
    if total == 0 or "DIAS_PERM" not in df_sub.columns:
        return [{"bucket": b, "labelEn": en, "labelPt": pt, "count": 0, "pct": 0.0} for b, en, pt in specs]
    dp = pd.to_numeric(df_sub["DIAS_PERM"], errors="coerce")
    valid = dp[dp.notna() & (dp >= 0)]
    bins = pd.cut(valid, bins=[-1, 0, 3, 7, 14, 1_000_000], labels=[b for b, _, _ in specs])
    vc = bins.value_counts().to_dict()
    denom = int(len(valid)) or 1
    return [
        {
            "bucket": b,
            "labelEn": en,
            "labelPt": pt,
            "count": int(vc.get(b, 0)),
            "pct": round((int(vc.get(b, 0)) / denom) * 100.0, 1) if len(valid) else 0.0,
        }
        for b, en, pt in specs
    ]


def analyze_factorial_profile(
    df: pd.DataFrame,
    target_munic: str = "314330",
) -> Dict[str, Any]:
    """Compute factorial & care-profile dimensions (sex, urgency, care flow, network, LOS buckets, mortality, quarters)."""
    total_all = int(len(df))
    if total_all == 0:
        return {
            "sex_distribution": {
                "all_pediatric": _sex_breakdown(df),
                "chapter_v": _sex_breakdown(df),
                "depressive_f32_f33": _sex_breakdown(df),
                "chapter_v_sex_by_age": [],
            },
            "care_urgency": {
                "all_pediatric": {"elective_01": 0, "urgency_02": 0, "other": 0, "urgency_pct": 0.0},
                "chapter_v": {"elective_01": 0, "urgency_02": 0, "other": 0, "urgency_pct": 0.0},
            },
            "territorial_flow": {
                "target_munic": target_munic,
                "all_pediatric": {"in_munic_count": 0, "outside_munic_count": 0, "in_munic_pct": 0.0},
                "chapter_v": {"in_munic_count": 0, "outside_munic_count": 0, "in_munic_pct": 0.0, "outside_top_munics": []},
            },
            "ward_specialty_and_network": {
                "chapter_v_specialties": [],
                "chapter_v_distinct_cnes": 0,
                "chapter_v_top_cnes": [],
                "chapter_v_top2_cnes_share_pct": 0.0,
            },
            "los_buckets": {
                "all_pediatric": _los_bucket_breakdown(df),
                "chapter_v": _los_bucket_breakdown(df),
            },
            "mortality": {
                "all_pediatric_deaths": 0,
                "all_pediatric_rate_pct": 0.0,
                "chapter_v_deaths": 0,
                "chapter_v_rate_pct": 0.0,
            },
            "quarterly_seasonality": {
                "quarters": [],
                "chapter_v_h2_share_pct": 0.0,
            },
        }

    work = df.copy()
    work["_DIAG_NORM"] = work["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in work.columns else ""
    work["_AGE_STRATUM"] = work.apply(_normalized_age_label, axis=1)
    cap5 = work[work["_DIAG_NORM"].apply(is_chapter_v_code)]
    dep = work[work["_DIAG_NORM"].str.startswith(("F32", "F33"))]
    cap5_n = int(len(cap5))

    # 1. Sex by age in Chapter V
    sex_by_age: List[Dict[str, Any]] = []
    if cap5_n > 0 and "SEXO" in cap5.columns:
        sx_c = cap5["SEXO"].fillna("").astype(str).str.strip()
        for a_en, a_pt in AGE_STRATA_ORDER:
            mask = cap5["_AGE_STRATUM"] == a_en
            m_cnt = int((mask & (sx_c == "1")).sum())
            f_cnt = int((mask & (sx_c == "3")).sum())
            o_cnt = int(mask.sum()) - m_cnt - f_cnt
            sex_by_age.append({"ageEn": a_en, "agePt": a_pt, "male": m_cnt, "female": f_cnt, "other": o_cnt, "total": int(mask.sum())})
    else:
        for a_en, a_pt in AGE_STRATA_ORDER:
            sex_by_age.append({"ageEn": a_en, "agePt": a_pt, "male": 0, "female": 0, "other": 0, "total": 0})

    # 2. Care urgency (CAR_INT: 01 Elective, 02 Urgency)
    def _urgency_stats(sub_df: pd.DataFrame) -> Dict[str, Any]:
        n = int(len(sub_df))
        if n == 0 or "CAR_INT" not in sub_df.columns:
            return {"elective_01": 0, "urgency_02": 0, "other": n, "urgency_pct": 0.0}
        ci = sub_df["CAR_INT"].fillna("").astype(str).str.strip().str.zfill(2)
        e1 = int((ci == "01").sum())
        u2 = int((ci == "02").sum())
        oth = n - e1 - u2
        return {"elective_01": e1, "urgency_02": u2, "other": oth, "urgency_pct": round((u2 / n) * 100.0, 1)}

    # 3. Territorial flow (MUNIC_MOV vs target_munic)
    def _flow_stats(sub_df: pd.DataFrame, with_top: bool = False) -> Dict[str, Any]:
        n = int(len(sub_df))
        if n == 0 or "MUNIC_MOV" not in sub_df.columns:
            res: Dict[str, Any] = {"in_munic_count": 0, "outside_munic_count": 0, "in_munic_pct": 0.0}
            if with_top:
                res["outside_top_munics"] = []
            return res
        mm = sub_df["MUNIC_MOV"].fillna("").astype(str).str.strip().str.slice(0, 6)
        in_c = int((mm == target_munic).sum())
        out_c = n - in_c
        res = {"in_munic_count": in_c, "outside_munic_count": out_c, "in_munic_pct": round((in_c / n) * 100.0, 1)}
        if with_top:
            out_vc = mm[mm != target_munic].value_counts().head(5).to_dict()
            res["outside_top_munics"] = [{"municMov": str(k), "count": int(v)} for k, v in out_vc.items()]
        return res

    # 4. Ward specialty (ESPEC) & Hospital network (CNES)
    espec_labels = {
        "87": ("Mental Health in General Hospital (ESPEC 87)", "Saúde Mental em Hospital Geral (ESPEC 87)"),
        "05": ("Psychiatry (ESPEC 05)", "Psiquiatria (ESPEC 05)"),
        "03": ("Internal Medicine (ESPEC 03)", "Clínica Médica (ESPEC 03)"),
        "07": ("Pediatrics (ESPEC 07)", "Pediatria (ESPEC 07)"),
        "01": ("Surgery (ESPEC 01)", "Cirurgia (ESPEC 01)"),
    }
    spec_rows: List[Dict[str, Any]] = []
    if cap5_n > 0 and "ESPEC" in cap5.columns:
        esp = cap5["ESPEC"].fillna("").astype(str).str.strip().str.zfill(2)
        for code, cnt in esp.value_counts().items():
            en_l, pt_l = espec_labels.get(str(code), (f"Specialty ESPEC {code}", f"Especialidade ESPEC {code}"))
            spec_rows.append(
                {"code": str(code), "labelEn": en_l, "labelPt": pt_l, "count": int(cnt), "pct": round((int(cnt) / cap5_n) * 100.0, 1)}
            )

    top_cnes: List[Dict[str, Any]] = []
    distinct_cnes = 0
    top2_share = 0.0
    if cap5_n > 0 and "CNES" in cap5.columns:
        cnes_s = cap5["CNES"].fillna("").astype(str).str.strip()
        cnes_s = cnes_s[cnes_s != ""]
        distinct_cnes = int(cnes_s.nunique())
        cnes_vc = cnes_s.value_counts().head(5)
        for c_code, cnt in cnes_vc.items():
            top_cnes.append({"cnes": str(c_code), "count": int(cnt), "pct": round((int(cnt) / cap5_n) * 100.0, 1)})
        top2_sum = int(cnes_vc.head(2).sum())
        top2_share = round((top2_sum / cap5_n) * 100.0, 1)

    # 5. Mortality (MORTE == '1')
    def _death_cnt(sub_df: pd.DataFrame) -> int:
        if len(sub_df) == 0 or "MORTE" not in sub_df.columns:
            return 0
        return int((sub_df["MORTE"].fillna("").astype(str).str.strip() == "1").sum())

    all_deaths = _death_cnt(work)
    cap5_deaths = _death_cnt(cap5)

    # 6. Quarterly seasonality
    def _quarter_series(sub_df: pd.DataFrame) -> pd.Series:
        if len(sub_df) == 0:
            return pd.Series(dtype="string")
        if "MES_CMPT" in sub_df.columns:
            m_num = pd.to_numeric(sub_df["MES_CMPT"], errors="coerce")
        else:
            m_num = pd.Series(pd.NA, index=sub_df.index)
        if m_num.isna().all():
            comp_s = sub_df.apply(_resolve_competency, axis=1)
            m_num = pd.to_numeric(comp_s.str.slice(5, 7), errors="coerce")
        return ((m_num - 1) // 3 + 1).map({1: "Q1", 2: "Q2", 3: "Q3", 4: "Q4"}).fillna("Q?")

    q_all = _quarter_series(work).value_counts().to_dict()
    q_cap5 = _quarter_series(cap5).value_counts().to_dict()
    quarters = []
    for q_lbl, en_sub, pt_sub in [
        ("Q1", "Q1 (Jan–Mar)", "T1 (Jan–Mar)"),
        ("Q2", "Q2 (Apr–Jun)", "T2 (Abr–Jun)"),
        ("Q3", "Q3 (Jul–Sep)", "T3 (Jul–Set)"),
        ("Q4", "Q4 (Oct–Dec)", "T4 (Out–Dez)"),
    ]:
        c_cv = int(q_cap5.get(q_lbl, 0))
        c_all = int(q_all.get(q_lbl, 0))
        quarters.append(
            {
                "quarter": q_lbl,
                "labelEn": en_sub,
                "labelPt": pt_sub,
                "chapter_v_aihs": c_cv,
                "chapter_v_pct": round((c_cv / cap5_n) * 100.0, 1) if cap5_n else 0.0,
                "all_pediatric_aihs": c_all,
            }
        )
    h2_cv = int(q_cap5.get("Q3", 0)) + int(q_cap5.get("Q4", 0))

    return {
        "sex_distribution": {
            "all_pediatric": _sex_breakdown(work),
            "chapter_v": _sex_breakdown(cap5),
            "depressive_f32_f33": _sex_breakdown(dep),
            "chapter_v_sex_by_age": sex_by_age,
        },
        "care_urgency": {
            "all_pediatric": _urgency_stats(work),
            "chapter_v": _urgency_stats(cap5),
        },
        "territorial_flow": {
            "target_munic": target_munic,
            "all_pediatric": _flow_stats(work, with_top=False),
            "chapter_v": _flow_stats(cap5, with_top=True),
        },
        "ward_specialty_and_network": {
            "chapter_v_specialties": spec_rows,
            "chapter_v_distinct_cnes": distinct_cnes,
            "chapter_v_top_cnes": top_cnes,
            "chapter_v_top2_cnes_share_pct": top2_share,
        },
        "los_buckets": {
            "all_pediatric": _los_bucket_breakdown(work),
            "chapter_v": _los_bucket_breakdown(cap5),
        },
        "mortality": {
            "all_pediatric_deaths": all_deaths,
            "all_pediatric_rate_pct": round((all_deaths / total_all) * 100.0, 2) if total_all else 0.0,
            "chapter_v_deaths": cap5_deaths,
            "chapter_v_rate_pct": round((cap5_deaths / cap5_n) * 100.0, 2) if cap5_n else 0.0,
        },
        "quarterly_seasonality": {
            "quarters": quarters,
            "chapter_v_h2_share_pct": round((h2_cv / cap5_n) * 100.0, 1) if cap5_n else 0.0,
        },
    }


def compute_epidemiological_expansion(
    df: pd.DataFrame,
    raw_dir: Optional[Path] = Path("data/raw/sihsus"),
) -> Dict[str, Any]:
    """Compute complete verified epidemiological dimensions & analytical reconciliation."""
    if df is None or len(df) == 0:
        empty_df = pd.DataFrame(
            columns=["N_AIH", "DIAG_PRINC", "FAIXA_ETARIA", "DIAS_PERM", "DT_INTER", "DT_SAIDA"]
        )
        plaus_empty = analyze_clinical_plausibility(empty_df, raw_dir=raw_dir)
        sec_empty = analyze_secondary_chapter_v(empty_df)
        x_empty = analyze_self_harm_x60_x84(empty_df, plausibility_info=plaus_empty)
        surv_empty = analyze_secondary_surveillance(empty_df, plausibility_info=plaus_empty)
        los_empty = analyze_length_of_stay(empty_df, sec_empty, x_empty)
        fact_empty = analyze_factorial_profile(empty_df)
        return {
            "analytics_version": ANALYTICS_VERSION,
            "total_accepted_aihs": 0,
            "unique_n_aih_count": 0,
            "chapter_v_by_age": analyze_chapter_v_by_age(empty_df),
            "clinical_plausibility": {k: v for k, v in plaus_empty.items() if not k.startswith("_")},
            "secondary_chapter_v": {k: v for k, v in sec_empty.items() if not k.startswith("_")},
            "self_harm_x60_x84": {k: v for k, v in x_empty.items() if not k.startswith("_")},
            "secondary_surveillance": {k: v for k, v in surv_empty.items() if not k.startswith("_")},
            "factorial_profile": fact_empty,
            "research_explorer_records": [],
            "length_of_stay": los_empty,
            "reconciliation": {
                "total_accepted_aihs": 0,
                "unique_n_aih_count": 0,
                "principal_chapter_v_aihs": 0,
                "secondary_chapter_v_aihs": 0,
                "any_chapter_v_unique_aihs": 0,
                "self_harm_x60_x84_aihs": 0,
                "overlap_x60_x84_and_principal_chapv": 0,
                "overlap_x60_x84_and_secondary_chapv": 0,
                "clinical_plausibility_flagged_aihs": 0,
                "undetermined_intent_y10_y34_aihs": 0,
                "drug_poisoning_t36_t50_aihs": 0,
                "self_harm_recheck_consistent": True,
                "valid_los_aihs": 0,
                "missing_or_invalid_los_aihs": 0,
                "missing_or_unclassifiable_age_aihs": 0,
                "missing_principal_diag_aihs": 0,
                "reconciliation_consistent": True,
            },
        }

    unique_ids = _row_unique_aih_key(df)
    chapv_age = analyze_chapter_v_by_age(df)
    plaus_full = analyze_clinical_plausibility(df, raw_dir=raw_dir)
    sec_full = analyze_secondary_chapter_v(df)
    x_full = analyze_self_harm_x60_x84(df, plausibility_info=plaus_full)
    surv_full = analyze_secondary_surveillance(df, plausibility_info=plaus_full)
    explorer_rows = build_research_explorer_records(df, plaus_full, sec_full, x_full, surv_full)
    los_res = analyze_length_of_stay(df, sec_full, x_full)
    fact_res = analyze_factorial_profile(df)

    diag_norm = df["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in df.columns else pd.Series("", index=df.index)
    prin_chapv_set = set(df.index[diag_norm.apply(is_chapter_v_code)])
    sec_chapv_set = set(sec_full["_matched_indices"])
    any_chapv_set = prin_chapv_set | sec_chapv_set
    x_all_set = set(x_full["_all_indices"])

    overlap_x_prin = len(x_all_set & prin_chapv_set)
    overlap_x_sec = len(x_all_set & sec_chapv_set)
    missing_age_all = int((df.apply(_normalized_age_label, axis=1) == UNCLASSIFIED_AGE_KEY).sum())
    missing_prin_diag = int((diag_norm == "").sum())

    all_los = los_res.get("cohorts", {}).get("all_accepted_aihs", {})
    valid_los_n = int(all_los.get("valid_los_count", 0)) if los_res.get("dias_perm_available") else 0
    invalid_los_n = int(len(df)) - valid_los_n
    sh_recheck_ok = bool((x_full.get("cross_check") or {}).get("recheck_partition_consistent", True))

    consistent = (
        bool(chapv_age["reconciled"])
        and bool(sec_full["reconciled_remaining_partition"])
        and (len(prin_chapv_set) + len(sec_chapv_set) == len(any_chapv_set))
        and (valid_los_n + invalid_los_n == int(len(df)))
        and sh_recheck_ok
    )

    plaus_public = {k: v for k, v in plaus_full.items() if not k.startswith("_")}
    sec_public = {k: v for k, v in sec_full.items() if not k.startswith("_")}
    x_public = {k: v for k, v in x_full.items() if not k.startswith("_")}
    surv_public = {k: v for k, v in surv_full.items() if not k.startswith("_")}

    return {
        "analytics_version": ANALYTICS_VERSION,
        "total_accepted_aihs": int(len(df)),
        "unique_n_aih_count": int(unique_ids.nunique()),
        "chapter_v_by_age": chapv_age,
        "clinical_plausibility": plaus_public,
        "secondary_chapter_v": sec_public,
        "self_harm_x60_x84": x_public,
        "secondary_surveillance": surv_public,
        "factorial_profile": fact_res,
        "research_explorer_records": explorer_rows,
        "length_of_stay": los_res,
        "reconciliation": {
            "total_accepted_aihs": int(len(df)),
            "principal_chapter_v_aihs": len(prin_chapv_set),
            "secondary_chapter_v_aihs": len(sec_chapv_set),
            "any_chapter_v_unique_aihs": len(any_chapv_set),
            "self_harm_x60_x84_aihs": len(x_all_set),
            "overlap_x60_x84_and_principal_chapv": overlap_x_prin,
            "overlap_x60_x84_and_secondary_chapv": overlap_x_sec,
            "clinical_plausibility_flagged_aihs": int(plaus_full.get("total_flagged_count", 0)),
            "undetermined_intent_y10_y34_aihs": int(surv_full["undetermined_intent_y10_y34"]["total_aihs"]),
            "drug_poisoning_t36_t50_aihs": int(surv_full["drug_poisoning_t36_t50"]["total_aihs"]),
            "self_harm_recheck_consistent": sh_recheck_ok,
            "valid_los_aihs": valid_los_n,
            "missing_or_invalid_los_aihs": invalid_los_n,
            "missing_or_unclassifiable_age_aihs": missing_age_all,
            "missing_principal_diag_aihs": missing_prin_diag,
            "reconciliation_consistent": consistent,
        },
    }


def export_plausibility_audit_artifacts(
    df: pd.DataFrame,
    local_csv_path: Optional[Path] = Path("data/validated/RDMG2024_plausibility_audit.csv"),
    public_md_path: Optional[Path] = Path("docs/clinical_plausibility_audit_2024.md"),
    raw_dir: Optional[Path] = Path("data/raw/sihsus"),
) -> Dict[str, Any]:
    """Export local-only full CSV audit trail and LGPD-sanitized versioned Markdown report."""
    plaus_full = analyze_clinical_plausibility(df, raw_dir=raw_dir)
    flagged_indices = plaus_full.get("_flagged_indices", [])
    row_flags = plaus_full.get("_row_flags", {})
    alert_map = plaus_full.get("_alert_id_by_idx", {})

    csv_written: Optional[str] = None
    if local_csv_path is not None:
        out_csv = Path(local_csv_path)
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        sub = df.loc[flagged_indices].copy() if flagged_indices else df.iloc[0:0].copy()
        sub.insert(0, "ALERT_ID", [alert_map.get(i, "") for i in sub.index])
        sub.insert(1, "PLAUSIBILITY_FLAG", [row_flags[i]["flag"] for i in sub.index])
        sub.insert(2, "PLAUSIBILITY_RULE_ID", [row_flags[i]["rule_id"] for i in sub.index])
        sub.insert(3, "PLAUSIBILITY_REASON_PT", [row_flags[i]["reason_pt"] for i in sub.index])
        sub.to_csv(out_csv, index=False, encoding="utf-8")
        csv_written = str(out_csv)

    md_written: Optional[str] = None
    if public_md_path is not None:
        out_md = Path(public_md_path)
        out_md.parent.mkdir(parents=True, exist_ok=True)
        sens = plaus_full.get("sensitivity_summary", {})
        lines: List[str] = [
            "# Auditoria de Plausibilidade Clínico-Etária / Clinical-Age Plausibility Audit (MG · 2024)",
            "",
            "> **LGPD / Privacidade:** Este relatório versionado é **100% sanitizado** (sem `N_AIH`, sem dia de nascimento em `NASC`, sem `CEP` e sem `CPF_AUT`). Registros aceitos originais nunca são apagados silenciosamente: o impacto é reportado via análise de sensibilidade.",
            ">",
            "> **LGPD / Privacy Notice:** This versioned report is **strictly sanitized** (no `N_AIH`, no full birth day in `NASC`, no `CEP`, no `CPF_AUT`). Accepted records are never silently deleted; clinical anomalies are surfaced via sensitivity analysis.",
            "",
            "## Resumo de Sensibilidade / Sensitivity Summary",
            "",
            "| Indicador / Indicator | Bruto Aceito (Raw Accepted) | Clinicamente Plausível (Plausible) | Sinalizados (Anomalia / Revisão) |",
            "| :--- | ---: | ---: | ---: |",
            f"| Capítulo V Primário (`F00–F99`) | {sens.get('chapter_v_raw', 0)} | {sens.get('chapter_v_plausible_only', 0)} | {sens.get('chapter_v_flagged_anomaly', 0)} anomalia · {sens.get('chapter_v_flagged_review', 0)} revisão |",
            f"| Episódios Depressivos (`F32–F33`) | {sens.get('depressive_raw', 0)} | {sens.get('depressive_plausible_only', 0)} | {sens.get('depressive_flagged_anomaly', 0)} anomalia · {sens.get('depressive_flagged_review', 0)} revisão |",
            f"| Lesões Autoprovocadas (`X60–X84`) | {sens.get('self_harm_raw', 0)} | {sens.get('self_harm_plausible_only', 0)} ({sens.get('self_harm_excluding_review', 0)} sem revisão 5–9a) | {sens.get('self_harm_flagged_anomaly', 0)} anomalia · {sens.get('self_harm_flagged_review', 0)} revisão |",
            "",
            "## Registros Sinalizados / Flagged Evidence Records",
            "",
        ]
        for rec in plaus_full.get("flagged_records", []):
            sec_txt = ", ".join(f"{s['column']}={s['code']}" for s in rec.get("secondaryDiagnoses", [])) or "Nenhum / None"
            lines.extend(
                [
                    f"### <a id=\"{rec['anchorId']}\"></a>{rec['alertId']} · `{rec['flag']}` (`{rec['competency']}` · `{rec['diagPrinc']}`)",
                    "",
                    f"- **Regra / Rule:** `{rec['ruleId']}` (Severidade / Severity: `{rec['severity']}`)",
                    f"- **Motivo (PT-BR):** {rec['reasonPt']}",
                    f"- **Reason (EN):** {rec['reasonEn']}",
                    f"- **Arquivo Fonte / Source File:** `{rec.get('sourceFile') or 'N/A'}` · SHA-256 prefix: `{rec.get('sourceSha256Prefix') or 'N/A'}`",
                    f"- **Inspeção Local (CLI):** `{rec['localCliCommand']}`",
                    "",
                    "| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |",
                    "| :--- | :--- | :--- | :--- |",
                    f"| `MUNIC_RES` / `MUNIC_MOV` | `{rec.get('municRes')}` / `{rec.get('municMov')}` | `ESPEC` / `PROC_REA` | `{rec.get('espec')}` / `{rec.get('procRea')}` |",
                    f"| `COD_IDADE` / `IDADE` | `{rec.get('codIdade')}` / `{rec.get('idadeRaw')}` ({rec.get('idadeAnos')}a · `{rec.get('ageStratum')}`) | `DIAS_PERM` / `IDENT` | `{rec.get('diasPerm')}`d / `{rec.get('ident')}` |",
                    f"| `NASC` (mascarado) / `SEXO` | `{rec.get('nascYm')}` / `{rec.get('sexo')}` | `DIAG_PRINC` / Secundários | `{rec.get('diagPrinc')}` / `{sec_txt}` |",
                    f"| `COBRANCA` / `CNES` | `{rec.get('cobranca')}` / `{rec.get('cnes')}` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |",
                    "",
                ]
            )
        out_md.write_text("\n".join(lines), encoding="utf-8", newline="\n")
        md_written = str(out_md)

    return {
        "total_flagged_count": plaus_full.get("total_flagged_count", 0),
        "anomaly_count": plaus_full.get("anomaly_count", 0),
        "review_required_count": plaus_full.get("review_required_count", 0),
        "local_csv_path": csv_written,
        "public_md_path": md_written,
        "flagged_records": plaus_full.get("flagged_records", []),
    }


build_epidemiological_analytics = compute_epidemiological_expansion
