"""Stage 1 (Data Engineering / Data Quality) ETL pipeline for SIH/SUS records.

Applies config-driven geographic filtering, age standardization (0–17 years and 5 strata),
date validation, ICD-10 grouping, and IDENT continuity flagging.
"""

import argparse
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd

from src.extract_pilot import load_config
from src.quality_checks import summarize_quality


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


def map_icd10_group(code: str, group_prefixes: Dict[str, list[str]]) -> str:
    """Classify a DIAG_PRINC code into a configured target diagnostic group."""
    clean_code = str(code or "").strip().upper()
    for group_name, prefixes in group_prefixes.items():
        valid_prefixes = [p.upper() for p in prefixes if p and p != "TBD_IN_PILOT"]
        if any(clean_code.startswith(prefix) for prefix in valid_prefixes):
            return group_name
    return "other_or_unmapped"


def transform_admissions(
    df: pd.DataFrame,
    munic_res_code: str | None = None,
    group_prefixes: Dict[str, list[str]] | None = None,
) -> Tuple[pd.DataFrame, Dict[str, int]]:
    """Clean and standardize SIH/SUS records while tracking exclusions."""
    work = df.copy()
    audit: Dict[str, int] = {"raw_rows": int(len(work))}

    if munic_res_code and munic_res_code != "TBD_IN_PILOT" and "MUNIC_RES" in work.columns:
        work = work[work["MUNIC_RES"].astype(str).str.strip() == str(munic_res_code)]
    audit["after_munic_res_filter"] = int(len(work))

    # NOTE: Confirm SIH/SUS <1 year encoding (e.g., COD_IDADE) during Week 1 before running on raw files.
    work["IDADE_ANOS"] = pd.to_numeric(work["IDADE"], errors="coerce")
    work["FAIXA_ETARIA"] = work["IDADE_ANOS"].apply(assign_age_stratum)
    work = work[work["FAIXA_ETARIA"].notna()].copy()
    audit["after_age_0_17_filter"] = int(len(work))

    work["DT_INTER"] = pd.to_datetime(work["DT_INTER"], errors="coerce")
    work["DT_SAIDA"] = pd.to_datetime(work["DT_SAIDA"], errors="coerce")
    valid_dates = work["DT_INTER"].notna() & work["DT_SAIDA"].notna() & (work["DT_SAIDA"] >= work["DT_INTER"])
    work = work[valid_dates].copy()
    audit["after_date_validation"] = int(len(work))

    work["ANO_INTER"] = work["DT_INTER"].dt.year
    prefixes = group_prefixes or {}
    work["GRUPO_CID10"] = work["DIAG_PRINC"].apply(lambda c: map_icd10_group(c, prefixes))
    work["TIPO_AIH"] = work["IDENT"].astype(str).str.strip()
    return work, audit


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean and transform SIH/SUS admissions data.")
    parser.add_argument("--input", required=True, help="Input CSV path")
    parser.add_argument("--output", default="data/processed/sih_clean.csv", help="Output CSV path")
    parser.add_argument("--config", default="config/project_config.yaml", help="Config YAML path")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    raw_df = pd.read_csv(args.input, dtype=str, low_memory=False)
    prefixes = {k: v["prefixes"] for k, v in cfg.get("icd10_target_groups", {}).items()}
    clean_df, audit = transform_admissions(
        raw_df,
        munic_res_code=cfg["scope"].get("municipality_ibge_code"),
        group_prefixes=prefixes,
    )

    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    clean_df.to_csv(out_path, index=False)
    print("Audit counts:", audit)
    print("Quality summary:", summarize_quality(clean_df))


if __name__ == "__main__":
    main()
