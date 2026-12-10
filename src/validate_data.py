"""Automated validation module separating blocking errors from non-blocking warnings."""

from dataclasses import asdict, dataclass, field
from typing import Dict, List

import pandas as pd

from src.quality_checks import check_age_range, check_date_consistency, check_required_columns

MANDATORY_CORE_FIELDS: List[str] = [
    "MUNIC_RES",
    "DIAG_PRINC",
    "SEXO",
    "IDADE",
    "DT_INTER",
    "DT_SAIDA",
    "IDENT",
]

SUPPLEMENTARY_FIELDS: List[str] = [
    "MUNIC_MOV",
    "DIAS_PERM",
    "VAL_TOT",
]


@dataclass
class ValidationReport:
    """Structured result from dataset validation."""

    status: str  # "PASSED", "PASSED_WITH_WARNINGS", or "FAILED"
    row_count: int
    errors: List[str] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)
    checks: List[Dict[str, str]] = field(default_factory=list)
    metrics: Dict[str, object] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def validate_admissions_dataset(
    df: pd.DataFrame,
    munic_res_code: str | None = None,
) -> ValidationReport:
    """Validate a transformed SIH/SUS dataset, separating blocking errors and warnings."""
    errors: List[str] = []
    warnings: List[str] = []
    checks: List[Dict[str, str]] = []

    row_count = int(len(df))
    if row_count == 0:
        errors.append("Dataset contains 0 rows after transformation.")
        checks.append({"check": "non_empty_dataset", "status": "ERROR", "detail": "0 rows"})
    else:
        checks.append({"check": "non_empty_dataset", "status": "PASS", "detail": f"{row_count} rows"})

    missing_core = check_required_columns(df, MANDATORY_CORE_FIELDS)
    if missing_core:
        msg = f"Missing mandatory core fields: {missing_core}"
        errors.append(msg)
        checks.append({"check": "mandatory_fields", "status": "ERROR", "detail": msg})
    else:
        checks.append({"check": "mandatory_fields", "status": "PASS", "detail": "All 7 core fields present"})

    missing_supp = check_required_columns(df, SUPPLEMENTARY_FIELDS)
    if missing_supp:
        msg = f"Missing supplementary fields (verify DATASUS export format): {missing_supp}"
        warnings.append(msg)
        checks.append({"check": "supplementary_fields", "status": "WARN", "detail": msg})
    else:
        checks.append({"check": "supplementary_fields", "status": "PASS", "detail": "All supplementary fields present"})

    if row_count > 0 and "IDADE_ANOS" in df.columns:
        invalid_ages = check_age_range(df, "IDADE_ANOS")
        if invalid_ages > 0:
            msg = f"Found {invalid_ages} rows with age outside 0–17 range."
            errors.append(msg)
            checks.append({"check": "age_range_0_17", "status": "ERROR", "detail": msg})
        else:
            checks.append({"check": "age_range_0_17", "status": "PASS", "detail": "All ages within 0–17"})

    if row_count > 0 and {"DT_INTER", "DT_SAIDA"}.issubset(df.columns):
        invalid_dates = check_date_consistency(df)
        if invalid_dates > 0:
            msg = f"Found {invalid_dates} rows with invalid dates or DT_SAIDA < DT_INTER."
            errors.append(msg)
            checks.append({"check": "date_consistency", "status": "ERROR", "detail": msg})
        else:
            checks.append({"check": "date_consistency", "status": "PASS", "detail": "All admission/discharge dates valid"})

    if row_count > 0 and munic_res_code and munic_res_code != "TBD_IN_PILOT" and "MUNIC_RES" in df.columns:
        mismatch = int((df["MUNIC_RES"].astype(str).str.strip() != str(munic_res_code)).sum())
        if mismatch > 0:
            msg = f"Found {mismatch} rows where MUNIC_RES != {munic_res_code}."
            errors.append(msg)
            checks.append({"check": "munic_res_filter", "status": "ERROR", "detail": msg})
        else:
            checks.append({"check": "munic_res_filter", "status": "PASS", "detail": f"All rows match MUNIC_RES={munic_res_code}"})

    # Non-blocking epidemiological & missingness warnings
    missing_counts = {col: int(df[col].isna().sum()) for col in df.columns if df[col].isna().any()}
    if missing_counts:
        msg = f"Null values detected in columns: {missing_counts}"
        warnings.append(msg)
        checks.append({"check": "missing_values", "status": "WARN", "detail": msg})
    else:
        checks.append({"check": "missing_values", "status": "PASS", "detail": "No null values in dataset"})

    ident_dist: Dict[str, int] = {}
    if "IDENT" in df.columns and row_count > 0:
        ident_dist = {str(k): int(v) for k, v in df["IDENT"].astype(str).value_counts(dropna=False).items()}
        if len(ident_dist) > 1:
            msg = f"Multiple IDENT codes detected {ident_dist}; separate initial vs. continuation AIHs before counting admissions."
            warnings.append(msg)
            checks.append({"check": "ident_continuity", "status": "WARN", "detail": msg})
        else:
            checks.append({"check": "ident_continuity", "status": "PASS", "detail": f"Single IDENT code: {ident_dist}"})

    year_dist: Dict[str, int] = {}
    if "ANO_INTER" in df.columns and row_count > 0:
        year_dist = {str(k): int(v) for k, v in df["ANO_INTER"].value_counts().sort_index().items()}
        if "2025" in year_dist:
            msg = "2025 records present: verify monthly DATASUS consolidation before full-year comparisons."
            warnings.append(msg)
            checks.append({"check": "coverage_2025", "status": "WARN", "detail": msg})

    # Length of stay (DIAS_PERM) and total value (VAL_TOT) consistency warnings
    if row_count > 0 and "DIAS_PERM" in df.columns:
        los_vals = pd.to_numeric(df["DIAS_PERM"], errors="coerce")
        invalid_los = int((los_vals.isna() | (los_vals < 0)).sum())
        if invalid_los > 0:
            msg = f"DIAS_PERM has {invalid_los} missing/negative values; inspect before computing LOS averages."
            warnings.append(msg)
            checks.append({"check": "dias_perm_consistency", "status": "WARN", "detail": msg})
        else:
            checks.append({"check": "dias_perm_consistency", "status": "PASS", "detail": "All DIAS_PERM values >= 0"})

    if row_count > 0 and "VAL_TOT" in df.columns:
        val_vals = pd.to_numeric(df["VAL_TOT"], errors="coerce")
        invalid_val = int((val_vals.isna() | (val_vals < 0)).sum())
        if invalid_val > 0:
            msg = f"VAL_TOT has {invalid_val} missing/negative values; inspect before aggregating costs."
            warnings.append(msg)
            checks.append({"check": "val_tot_consistency", "status": "WARN", "detail": msg})
        else:
            checks.append({"check": "val_tot_consistency", "status": "PASS", "detail": "All VAL_TOT values >= 0"})

    status = "FAILED" if errors else ("PASSED_WITH_WARNINGS" if warnings else "PASSED")
    return ValidationReport(
        status=status,
        row_count=row_count,
        errors=errors,
        warnings=warnings,
        checks=checks,
        metrics={
            "missing_counts": missing_counts,
            "ident_distribution": ident_dist,
            "year_distribution": year_dist,
        },
    )
