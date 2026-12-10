"""Stage 1 (Data Engineering / Data Quality) ETL pipeline for SIH/SUS records.

Applies config-driven geographic filtering (`MUNIC_RES`), SIH/SUS age normalization
(`COD_IDADE` + `IDADE` for 0–17 years and 5 strata), date consistency validation,
mutually exclusive ICD-10 primary grouping, IDENT continuity flagging, and mathematically
balanced stage-by-stage reconciliation with multi-reason rejection tracking.
"""

import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

from src.extract_pilot import load_config, read_source_dataframe
from src.quality_checks import summarize_quality

ETL_VERSION = "1.1.0"
RULES_VERSION = "2024.1-pilot-verified"


def normalize_sih_age_years(df: pd.DataFrame) -> pd.Series:
    """Normalize SIH/SUS age to completed years using COD_IDADE when available.

    Observed SIH/SUS COD_IDADE mapping in RD microdata:
      - '2': days (0–30 days -> 0 completed years / < 1 year)
      - '3': months (1–11 months -> 0 completed years / < 1 year; >= 12 -> months // 12)
      - '4': years (1–99)
      - '5': 100+ years (100 + IDADE)
    If COD_IDADE is absent (e.g., simplified CSV fixtures), falls back to numeric IDADE.
    """
    raw_age = pd.to_numeric(df.get("IDADE"), errors="coerce")
    if "COD_IDADE" not in df.columns:
        return raw_age

    codes = df["COD_IDADE"].astype(str).str.strip()
    years = pd.Series(float("nan"), index=df.index, dtype="float64")
    years = years.mask(codes == "2", 0.0)
    years = years.mask(codes == "3", (raw_age // 12).where(raw_age >= 0))
    years = years.mask(codes == "4", raw_age)
    years = years.mask(codes == "5", 100.0 + raw_age)
    return years


def assign_age_stratum(age_years: float) -> str | None:
    """Map numeric age in years (0–17) to one of the 5 epidemiological strata."""
    if pd.isna(age_years) or age_years < 0 or age_years > 17:
        return None
    if age_years < 1:
        return "< 1 year"
    if age_years <= 4:
        return "1 to 4 years"
    if age_years <= 9:
        return "5 to 9 years"
    if age_years <= 14:
        return "10 to 14 years"
    return "15 to 17 years"


def map_icd10_group(code: str, group_prefixes: Dict[str, List[str]]) -> str:
    """Classify DIAG_PRINC into mutually exclusive configured groups (longest prefix first)."""
    clean_code = str(code or "").strip().upper()
    candidates: List[Tuple[int, str]] = []
    for group_name, prefixes in group_prefixes.items():
        for raw_prefix in prefixes:
            prefix = str(raw_prefix or "").strip().upper()
            if prefix and prefix != "TBD_IN_PILOT" and clean_code.startswith(prefix):
                candidates.append((len(prefix), group_name))
    if candidates:
        candidates.sort(key=lambda item: item[0], reverse=True)
        return candidates[0][1]
    return "other_or_unmapped"


def transform_with_rejected(
    df: pd.DataFrame,
    munic_res_code: str | None = None,
    group_prefixes: Dict[str, List[str]] | None = None,
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, object]]:
    """Clean and standardize SIH/SUS records with exact stage-by-stage reconciliation.

    Evaluates all quality rules per row so unique rejected records are never double-counted,
    multiple failing reasons are preserved in `ALL_REJECTION_REASONS`, and sequential stage
    funnel counts reconcile mathematically with zero unallocated rows.
    """
    work = df.copy()
    raw_rows = int(len(work))

    # Stage 1 rule: primary territory (MUNIC_RES)
    if munic_res_code and munic_res_code != "TBD_IN_PILOT" and "MUNIC_RES" in work.columns:
        munic_ok = work["MUNIC_RES"].astype(str).str.strip() == str(munic_res_code)
    else:
        munic_ok = pd.Series(True, index=work.index)

    # Stage 2 rule: standardized age 0–17
    work["IDADE_ANOS"] = normalize_sih_age_years(work)
    work["FAIXA_ETARIA"] = work["IDADE_ANOS"].apply(assign_age_stratum)
    age_ok = work["FAIXA_ETARIA"].notna()

    # Stage 3 rule: valid admission/discharge dates with DT_SAIDA >= DT_INTER
    dt_inter = pd.to_datetime(work.get("DT_INTER"), errors="coerce")
    dt_saida = pd.to_datetime(work.get("DT_SAIDA"), errors="coerce")
    dates_missing_mask = dt_inter.isna() | dt_saida.isna()
    dates_order_mask = (~dates_missing_mask) & (dt_saida < dt_inter)
    dates_ok = (~dates_missing_mask) & (~dates_order_mask)
    work["DT_INTER"] = dt_inter
    work["DT_SAIDA"] = dt_saida

    # Stage 4 rule: core analytical data quality / non-blank diagnosis & AIH identifier
    diag_series = (
        work["DIAG_PRINC"].astype("string").str.strip()
        if "DIAG_PRINC" in work.columns
        else pd.Series("OK", index=work.index, dtype="string")
    )
    ident_series = (
        work["IDENT"].astype("string").str.strip()
        if "IDENT" in work.columns
        else pd.Series("1", index=work.index, dtype="string")
    )
    quality_ok = diag_series.notna() & (diag_series != "") & ident_series.notna() & (ident_series != "")

    valid_mask = munic_ok & age_ok & dates_ok & quality_ok

    # Sequential funnel metrics (strictly additive & balanced)
    rejected_stage_1_geo = int((~munic_ok).sum())
    after_munic_res = int(munic_ok.sum())

    target_age_fail = munic_ok & (~age_ok)
    rejected_stage_2_age = int(target_age_fail.sum())
    after_age_0_17 = int((munic_ok & age_ok).sum())

    target_date_fail_only = munic_ok & age_ok & (~dates_ok)
    rejected_stage_3_dates = int(target_date_fail_only.sum())
    after_date_validation = int((munic_ok & age_ok & dates_ok).sum())

    target_quality_fail_only = munic_ok & age_ok & dates_ok & (~quality_ok)
    rejected_stage_4_quality = int(target_quality_fail_only.sum())
    final_validated = int(valid_mask.sum())

    # Rule-level failure events across ALL rows (may sum >= unique_rejected_records when >1 fails)
    rule_events = {
        "MUNIC_RES_MISMATCH": int((~munic_ok).sum()),
        "AGE_OUT_OF_RANGE_OR_INVALID": int((~age_ok).sum()),
        "INVALID_OR_INCONSISTENT_DATES": int((~dates_ok).sum()),
        "DATA_INTEGRITY_OR_MISSING_CORE": int((~quality_ok).sum()),
    }
    target_rule_events = {
        "AGE_OUT_OF_RANGE_OR_INVALID": int((munic_ok & (~age_ok)).sum()),
        "INVALID_OR_INCONSISTENT_DATES": int((munic_ok & (~dates_ok)).sum()),
        "DATA_INTEGRITY_OR_MISSING_CORE": int((munic_ok & (~quality_ok)).sum()),
    }

    fail_count_per_row = (
        (~munic_ok).astype(int)
        + (~age_ok).astype(int)
        + (~dates_ok).astype(int)
        + (~quality_ok).astype(int)
    )
    multi_reason_total = int((fail_count_per_row > 1).sum())
    multi_reason_target = int((munic_ok & (fail_count_per_row > 1)).sum())

    # Classify each unique rejected row once with primary stage + full failing rule list
    rej_mask = ~valid_mask
    if rej_mask.any():
        rejected_df = work.loc[rej_mask].copy()
        m_fail = ~munic_ok.loc[rej_mask]
        a_fail = ~age_ok.loc[rej_mask]
        d_fail = ~dates_ok.loc[rej_mask]
        q_fail = ~quality_ok.loc[rej_mask]

        primary_reason = pd.Series("DATA_INTEGRITY_OR_MISSING_CORE", index=rejected_df.index)
        primary_stage = pd.Series("STAGE_4_QUALITY", index=rejected_df.index)

        primary_reason = primary_reason.mask(d_fail, "INVALID_OR_INCONSISTENT_DATES")
        primary_stage = primary_stage.mask(d_fail, "STAGE_3_DATES")

        primary_reason = primary_reason.mask(a_fail, "AGE_OUT_OF_RANGE_OR_INVALID")
        primary_stage = primary_stage.mask(a_fail, "STAGE_2_AGE")

        primary_reason = primary_reason.mask(m_fail, "MUNIC_RES_MISMATCH")
        primary_stage = primary_stage.mask(m_fail, "STAGE_1_GEOGRAPHY")

        reason_tokens = pd.DataFrame(
            {
                "m": m_fail.map({True: "MUNIC_RES_MISMATCH", False: ""}),
                "a": a_fail.map({True: "AGE_OUT_OF_RANGE_OR_INVALID", False: ""}),
                "d": d_fail.map({True: "INVALID_OR_INCONSISTENT_DATES", False: ""}),
                "q": q_fail.map({True: "DATA_INTEGRITY_OR_MISSING_CORE", False: ""}),
            },
            index=rejected_df.index,
        )
        all_reasons = reason_tokens.apply(
            lambda r: "|".join(tok for tok in (r["m"], r["a"], r["d"], r["q"]) if tok),
            axis=1,
        )

        rejected_df["REJECTION_STAGE"] = primary_stage
        rejected_df["REJECTION_REASON"] = primary_reason
        rejected_df["ALL_REJECTION_REASONS"] = all_reasons
        rejected_df["REJECTION_RULE_COUNT"] = fail_count_per_row.loc[rej_mask].astype(int)
    else:
        rejected_df = pd.DataFrame(
            columns=list(work.columns)
            + ["REJECTION_STAGE", "REJECTION_REASON", "ALL_REJECTION_REASONS", "REJECTION_RULE_COUNT"]
        )

    clean_df = work.loc[valid_mask].copy()
    clean_df["ANO_INTER"] = clean_df["DT_INTER"].dt.year
    prefixes = group_prefixes or {}
    clean_df["GRUPO_CID10"] = clean_df["DIAG_PRINC"].apply(lambda c: map_icd10_group(c, prefixes))
    clean_df["TIPO_AIH"] = clean_df["IDENT"].astype(str).str.strip() if "IDENT" in clean_df.columns else ""

    unique_rejected = int(len(rejected_df))
    target_rejected_unique = int(rejected_stage_2_age + rejected_stage_3_dates + rejected_stage_4_quality)
    balanced = (
        raw_rows == after_munic_res + rejected_stage_1_geo
        and after_munic_res == after_age_0_17 + rejected_stage_2_age
        and after_age_0_17 == after_date_validation + rejected_stage_3_dates
        and after_date_validation == final_validated + rejected_stage_4_quality
        and raw_rows == final_validated + unique_rejected
        and after_munic_res == final_validated + target_rejected_unique
    )

    audit: Dict[str, object] = {
        "etl_version": ETL_VERSION,
        "rules_version": RULES_VERSION,
        "raw_rows": raw_rows,
        "after_munic_res_filter": after_munic_res,
        "after_age_0_17_filter": after_age_0_17,
        "after_date_validation": after_date_validation,
        "final_validated_rows": final_validated,
        "rejected_rows": unique_rejected,
        "rejected_stage_1_geography": rejected_stage_1_geo,
        "rejected_stage_2_age": rejected_stage_2_age,
        "rejected_stage_3_dates": rejected_stage_3_dates,
        "rejected_stage_4_quality": rejected_stage_4_quality,
        "rejected_target_municipality": target_rejected_unique,
        "multiple_rejection_records_total": multi_reason_total,
        "multiple_rejection_records_target": multi_reason_target,
        "date_diagnostics": {
            "all_missing_or_unparseable": int(dates_missing_mask.sum()),
            "all_discharge_before_admission": int(dates_order_mask.sum()),
            "target_missing_or_unparseable": int((munic_ok & dates_missing_mask).sum()),
            "target_discharge_before_admission": int((munic_ok & dates_order_mask).sum()),
        },
        "exclusion_categories": {
            "A_geography": rejected_stage_1_geo,
            "B_age": rejected_stage_2_age,
            "C_dates": rejected_stage_3_dates,
            "D_data_integrity_quality": rejected_stage_4_quality,
            "E_other_methodological": 0,
        },
        "rejection_events_by_rule": rule_events,
        "target_rejection_events_by_rule": target_rule_events,
        "reconciliation_balanced": balanced,
    }
    return clean_df, rejected_df, audit


def transform_admissions(
    df: pd.DataFrame,
    munic_res_code: str | None = None,
    group_prefixes: Dict[str, List[str]] | None = None,
) -> Tuple[pd.DataFrame, Dict[str, object]]:
    """Clean and standardize SIH/SUS records while tracking exclusion counts."""
    clean_df, _, audit = transform_with_rejected(
        df,
        munic_res_code=munic_res_code,
        group_prefixes=group_prefixes,
    )
    return clean_df, audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and transform SIH/SUS admissions data.")
    parser.add_argument("--input", required=True, help="Input .dbc or .csv path")
    parser.add_argument("--output", default="data/processed/sih_clean.csv", help="Output CSV path")
    parser.add_argument("--config", default="config/project_config.yaml", help="Config YAML path")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    raw_df = read_source_dataframe(Path(args.input))
    prefixes = {k: v["prefixes"] for k, v in cfg.get("icd10_target_groups", {}).items()}
    clean_df, rejected_df, audit = transform_with_rejected(
        raw_df,
        munic_res_code=cfg["scope"].get("municipality_ibge_code"),
        group_prefixes=prefixes,
    )

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(out_path, index=False)
    if not rejected_df.empty:
        rej_path = out_path.parent / f"{out_path.stem}_rejected.csv"
        rejected_df.to_csv(rej_path, index=False)
    print("Audit counts:", audit)
    print("Quality summary:", summarize_quality(clean_df))


if __name__ == "__main__":
    main()
