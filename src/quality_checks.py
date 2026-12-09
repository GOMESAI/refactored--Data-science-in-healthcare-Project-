"""Data quality validation checks for SIH/SUS hospital admission records."""

from typing import Dict, Iterable, List

import pandas as pd

EXPECTED_SIH_FIELDS: List[str] = [
    "MUNIC_RES",
    "MUNIC_MOV",
    "DIAG_PRINC",
    "SEXO",
    "IDADE",
    "DT_INTER",
    "DT_SAIDA",
    "DIAS_PERM",
    "VAL_TOT",
    "IDENT",
]


def check_required_columns(
    df: pd.DataFrame, required_columns: Iterable[str] = EXPECTED_SIH_FIELDS
) -> List[str]:
    """Return any expected SIH/SUS columns missing from the dataframe."""
    return [col for col in required_columns if col not in df.columns]


def check_age_range(df: pd.DataFrame, age_col: str = "IDADE_ANOS") -> int:
    """Count rows where standardized age falls outside the 0–17 target range."""
    if age_col not in df.columns:
        raise KeyError(f"Missing column: {age_col}")
    ages = pd.to_numeric(df[age_col], errors="coerce")
    invalid_mask = ages.isna() | (ages < 0) | (ages > 17)
    return int(invalid_mask.sum())


def check_date_consistency(
    df: pd.DataFrame, start_col: str = "DT_INTER", end_col: str = "DT_SAIDA"
) -> int:
    """Count rows with unparseable dates or discharge earlier than admission."""
    start = pd.to_datetime(df[start_col], errors="coerce")
    end = pd.to_datetime(df[end_col], errors="coerce")
    invalid_mask = start.isna() | end.isna() | (end < start)
    return int(invalid_mask.sum())


def summarize_quality(df: pd.DataFrame, munic_res_code: str | None = None) -> Dict[str, object]:
    """Run core quality checks and return a structured audit summary."""
    missing_cols = check_required_columns(df)
    summary: Dict[str, object] = {
        "row_count": int(len(df)),
        "missing_expected_columns": missing_cols,
    }
    if "IDADE_ANOS" in df.columns:
        summary["invalid_age_rows"] = check_age_range(df, "IDADE_ANOS")
    if {"DT_INTER", "DT_SAIDA"}.issubset(df.columns):
        summary["invalid_date_rows"] = check_date_consistency(df)
    if munic_res_code and "MUNIC_RES" in df.columns:
        non_matching = (df["MUNIC_RES"].astype(str).str.strip() != str(munic_res_code)).sum()
        summary["non_matching_munic_res"] = int(non_matching)
    if "IDENT" in df.columns:
        summary["ident_distribution"] = df["IDENT"].astype(str).value_counts(dropna=False).to_dict()
    return summary
