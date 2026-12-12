"""Epidemiological Expansion & Length-of-Stay Analytics Engine (SIH/SUS Accepted AIHs).

Operates strictly on accepted inpatient AIH records produced by the Extraction Harness
(`src/transform_clean.py` + `src/validate_data.py`), preserving raw immutability,
unique AIH counting via `N_AIH`, and non-extrapolation methodological guardrails.
"""

from typing import Any, Dict, List, Optional, Sequence, Tuple

import pandas as pd

ANALYTICS_VERSION = "1.0.0"

AGE_STRATA_ORDER: List[Tuple[str, str]] = [
    ("< 1 year", "Menores de 1 ano"),
    ("1 to 4 years", "1 a 4 anos"),
    ("5 to 9 years", "5 a 9 anos"),
    ("10 to 14 years", "10 a 14 anos"),
    ("15 to 17 years", "15 to 17 anos"),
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


def analyze_self_harm_x60_x84(df: pd.DataFrame) -> Dict[str, Any]:
    """1.3 Independent dimension for ICD-10 X60–X84 with Chapter V association groups A/B/C."""
    work = df.copy()
    work["_AIH_ID"] = _row_unique_aih_key(work)
    work["_DIAG_NORM"] = work["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in work.columns else ""
    work["_AGE_STRATUM"] = work.apply(_normalized_age_label, axis=1)

    available_sec_cols = [c for c in ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS if c in work.columns]
    if "DIAG_SECUN" in work.columns and work["DIAG_SECUN"].apply(normalize_icd10_code).ne("").any():
        available_sec_cols.append("DIAG_SECUN")
    has_secondary_schema = bool(available_sec_cols)

    group_a_indices: List[Any] = []
    group_b_indices: List[Any] = []
    group_c_indices: List[Any] = []
    detail_rows: List[Dict[str, Any]] = []
    position_counts = {"principal": 0, "secondary": 0, "associated": 0}

    for idx, row in work.iterrows():
        prin_code = str(row["_DIAG_NORM"])
        sec_pairs = _extract_row_secondary_codes(row, available_sec_cols) if has_secondary_schema else []

        x_positions: List[str] = []
        x_codes: List[str] = []
        if is_self_harm_code(prin_code):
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

        all_diag_codes = ([prin_code] if prin_code else []) + [code for _, code in sec_pairs]
        has_chapter_v = any(is_chapter_v_code(code) for code in all_diag_codes)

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

        dp_val = pd.to_numeric(row.get("DIAS_PERM"), errors="coerce") if "DIAS_PERM" in work.columns else float("nan")
        detail_rows.append(
            {
                "nAih": str(row["_AIH_ID"]),
                "group": group_code,
                "ageStratum": str(row["_AGE_STRATUM"]),
                "diagPrinc": prin_code,
                "secondaryDiagnoses": [code for _, code in sec_pairs],
                "x60X84Codes": sorted(set(x_codes)),
                "positions": x_positions,
                "diasPerm": None if pd.isna(dp_val) else int(dp_val) if float(dp_val).is_integer() else round(float(dp_val), 2),
                "hasChapterVAssociation": has_chapter_v,
            }
        )

    matched_indices = group_a_indices + group_b_indices + group_c_indices
    matched_df = work.loc[matched_indices]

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
        "age_distribution": _age_distribution_dict(matched_df),
        "detail_rows": detail_rows,
        "_group_a_indices": group_a_indices,
        "_group_b_indices": group_b_indices,
        "_group_c_indices": group_c_indices,
        "_all_indices": matched_indices,
    }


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


def compute_epidemiological_expansion(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute complete verified epidemiological dimensions & analytical reconciliation."""
    if df is None or len(df) == 0:
        empty_df = pd.DataFrame(
            columns=["N_AIH", "DIAG_PRINC", "FAIXA_ETARIA", "DIAS_PERM", "DT_INTER", "DT_SAIDA"]
        )
        sec_empty = analyze_secondary_chapter_v(empty_df)
        x_empty = analyze_self_harm_x60_x84(empty_df)
        los_empty = analyze_length_of_stay(empty_df, sec_empty, x_empty)
        return {
            "analytics_version": ANALYTICS_VERSION,
            "total_accepted_aihs": 0,
            "unique_n_aih_count": 0,
            "chapter_v_by_age": analyze_chapter_v_by_age(empty_df),
            "secondary_chapter_v": {k: v for k, v in sec_empty.items() if not k.startswith("_")},
            "self_harm_x60_x84": {k: v for k, v in x_empty.items() if not k.startswith("_")},
            "length_of_stay": los_empty,
            "reconciliation": {
                "total_accepted_aihs": 0,
                "principal_chapter_v_aihs": 0,
                "secondary_chapter_v_aihs": 0,
                "any_chapter_v_unique_aihs": 0,
                "self_harm_x60_x84_aihs": 0,
                "overlap_x60_x84_and_principal_chapv": 0,
                "overlap_x60_x84_and_secondary_chapv": 0,
                "valid_los_aihs": 0,
                "missing_or_invalid_los_aihs": 0,
                "missing_or_unclassifiable_age_aihs": 0,
                "missing_principal_diag_aihs": 0,
                "reconciliation_consistent": True,
            },
        }

    unique_ids = _row_unique_aih_key(df)
    chapv_age = analyze_chapter_v_by_age(df)
    sec_full = analyze_secondary_chapter_v(df)
    x_full = analyze_self_harm_x60_x84(df)
    los_res = analyze_length_of_stay(df, sec_full, x_full)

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

    consistent = (
        bool(chapv_age["reconciled"])
        and bool(sec_full["reconciled_remaining_partition"])
        and (len(prin_chapv_set) + len(sec_chapv_set) == len(any_chapv_set))
        and (valid_los_n + invalid_los_n == int(len(df)))
    )

    sec_public = {k: v for k, v in sec_full.items() if not k.startswith("_")}
    x_public = {k: v for k, v in x_full.items() if not k.startswith("_")}

    return {
        "analytics_version": ANALYTICS_VERSION,
        "total_accepted_aihs": int(len(df)),
        "unique_n_aih_count": int(unique_ids.nunique()),
        "chapter_v_by_age": chapv_age,
        "secondary_chapter_v": sec_public,
        "self_harm_x60_x84": x_public,
        "length_of_stay": los_res,
        "reconciliation": {
            "total_accepted_aihs": int(len(df)),
            "principal_chapter_v_aihs": len(prin_chapv_set),
            "secondary_chapter_v_aihs": len(sec_chapv_set),
            "any_chapter_v_unique_aihs": len(any_chapv_set),
            "self_harm_x60_x84_aihs": len(x_all_set),
            "overlap_x60_x84_and_principal_chapv": overlap_x_prin,
            "overlap_x60_x84_and_secondary_chapv": overlap_x_sec,
            "valid_los_aihs": valid_los_n,
            "missing_or_invalid_los_aihs": invalid_los_n,
            "missing_or_unclassifiable_age_aihs": missing_age_all,
            "missing_principal_diag_aihs": missing_prin_diag,
            "reconciliation_consistent": consistent,
        },
    }
