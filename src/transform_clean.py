"""Stage 1 (Data Engineering / Data Quality) ETL pipeline for SIH/SUS records.

Applies config-driven geographic filtering, age standardization (0–17 years and 5 strata),
date validation, ICD-10 grouping, and IDENT continuity flagging while keeping rejected
records traceable.
"""

import argparse
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

from src.extract_pilot import load_config, read_source_dataframe
from src.quality_checks import summarize_quality


def normalize_sih_age_years(df: pd.DataFrame) -> pd.Series:
    """Normalize SIH/SUS age to completed years using COD_IDADE when available.

    Official SIH/SUS COD_IDADE mapping observed in RD microdata:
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
    """Classify a DIAG_PRINC code into a configured target diagnostic group."""
    clean_code = str(code or "").strip().upper()
    for group_name, prefixes in group_prefixes.items():
        valid_prefixes = [p.upper() for p in prefixes if p and p != "TBD_IN_PILOT"]
        if any(clean_code.startswith(prefix) for prefix in valid_prefixes):
            return group_name
    return "other_or_unmapped"


def transform_with_rejected(
    df: pd.DataFrame,
    munic_res_code: str | None = None,
    group_prefixes: Dict[str, List[str]] | None = None,
) -> Tuple[pd.DataFrame, pd.DataFrame, Dict[str, int]]:
    """Clean and standardize SIH/SUS records, returning (clean_df, rejected_df, audit)."""
    work = df.copy()
    audit: Dict[str, int] = {"raw_rows": int(len(work))}
    rejected_parts: List[pd.DataFrame] = []

    if munic_res_code and munic_res_code != "TBD_IN_PILOT" and "MUNIC_RES" in work.columns:
        keep_mask = work["MUNIC_RES"].astype(str).str.strip() == str(munic_res_code)
        if (~keep_mask).any():
            rej = work[~keep_mask].copy()
            rej["REJECTION_REASON"] = "MUNIC_RES_MISMATCH"
            rejected_parts.append(rej)
        work = work[keep_mask].copy()
    audit["after_munic_res_filter"] = int(len(work))

    work["IDADE_ANOS"] = normalize_sih_age_years(work)
    work["FAIXA_ETARIA"] = work["IDADE_ANOS"].apply(assign_age_stratum)
    age_mask = work["FAIXA_ETARIA"].notna()
    if (~age_mask).any():
        rej = work[~age_mask].copy()
        rej["REJECTION_REASON"] = "AGE_OUT_OF_RANGE_OR_INVALID"
        rejected_parts.append(rej)
    work = work[age_mask].copy()
    audit["after_age_0_17_filter"] = int(len(work))

    work["DT_INTER"] = pd.to_datetime(work.get("DT_INTER"), errors="coerce")
    work["DT_SAIDA"] = pd.to_datetime(work.get("DT_SAIDA"), errors="coerce")
    valid_dates = work["DT_INTER"].notna() & work["DT_SAIDA"].notna() & (work["DT_SAIDA"] >= work["DT_INTER"])
    if (~valid_dates).any():
        rej = work[~valid_dates].copy()
        rej["REJECTION_REASON"] = "INVALID_OR_INCONSISTENT_DATES"
        rejected_parts.append(rej)
    work = work[valid_dates].copy()
    audit["after_date_validation"] = int(len(work))

    work["ANO_INTER"] = work["DT_INTER"].dt.year
    prefixes = group_prefixes or {}
    work["GRUPO_CID10"] = work["DIAG_PRINC"].apply(lambda c: map_icd10_group(c, prefixes))
    work["TIPO_AIH"] = work["IDENT"].astype(str).str.strip()

    rejected_df = (
        pd.concat(rejected_parts, ignore_index=True)
        if rejected_parts
        else pd.DataFrame(columns=list(work.columns) + ["REJECTION_REASON"])
    )
    audit["rejected_rows"] = int(len(rejected_df))
    return work, rejected_df, audit


def transform_admissions(
    df: pd.DataFrame,
    munic_res_code: str | None = None,
    group_prefixes: Dict[str, List[str]] | None = None,
) -> Tuple[pd.DataFrame, Dict[str, int]]:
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
