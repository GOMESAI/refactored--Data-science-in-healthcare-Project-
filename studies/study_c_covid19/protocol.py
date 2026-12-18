"""Study C protocol runner: strictly 0–17 pediatric B34.2 + U07.1/U07.2 readiness check."""

import json
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from core.contracts import PEDIATRIC_AGE_STRATA, StudyProtocolSpec, enforce_pediatric_envelope
from src.privacy_filter import apply_complementary_suppression_row, make_cell

SPEC_STUDY_C = StudyProtocolSpec(
    study_id="study_c_covid19",
    title_en="Study C · Pediatric COVID-19 Surveillance (0–17y, B34.2 & U07.1/U07.2 Audit)",
    title_pt="Estudo C · COVID-19 Pediátrica (0–17a, B34.2 & Auditoria U07.1/U07.2)",
    target_scope_label="Minas Gerais pediatric hospital admissions (0–17 years strictly)",
    icd10_inclusion_rules=["B342 (DIAG_PRINC or DIAGSEC1..9)", "U071 / U072 readiness"],
    secondary_cause_rules=["B342", "U071", "U072"],
    municipality_filter=None,
    allow_adults=False,
)


def _norm(s: pd.Series) -> pd.Series:
    return s.fillna("").astype(str).str.strip().str.upper().str.replace(".", "", regex=False)


def run_study_c(df_input: pd.DataFrame, spec: StudyProtocolSpec, output_dir: Path) -> Dict[str, Any]:
    """Execute Pediatric COVID-19 Study C strictly constrained to 0–17 years."""
    pediatric_df, _, env_stats = enforce_pediatric_envelope(df_input)
    diag_princ = _norm(pediatric_df["DIAG_PRINC"])

    sec_cols: List[str] = [f"DIAGSEC{i}" for i in range(1, 10) if f"DIAGSEC{i}" in pediatric_df.columns]
    b342_primary = diag_princ.str.startswith("B342")
    u07_primary = diag_princ.str.startswith("U071") | diag_princ.str.startswith("U072")

    if sec_cols:
        b342_sec = pd.DataFrame({_c: _norm(pediatric_df[_c]).str.startswith("B342") for _c in sec_cols}).any(axis=1)
        u07_sec = pd.DataFrame(
            {_c: (_norm(pediatric_df[_c]).str.startswith("U071") | _norm(pediatric_df[_c]).str.startswith("U072")) for _c in sec_cols}
        ).any(axis=1)
    else:
        b342_sec = pd.Series(False, index=pediatric_df.index)
        u07_sec = pd.Series(False, index=pediatric_df.index)

    any_covid = b342_primary | b342_sec | u07_primary | u07_sec
    covid_df = pediatric_df.loc[any_covid].copy()

    age_raw_counts = [int((covid_df["FAIXA_ETARIA"] == stratum).sum()) for stratum in PEDIATRIC_AGE_STRATA]
    age_suppressed = apply_complementary_suppression_row(age_raw_counts)
    age_breakdown = [
        {"age_stratum": stratum, "count": cell["count"], "display": cell["display"], "suppressed": cell["suppressed"]}
        for stratum, cell in zip(PEDIATRIC_AGE_STRATA, age_suppressed)
    ]

    summary = {
        "study_id": spec.study_id,
        "grain_guardrail": "Unique pediatric N_AIH admissions (0–17 years strictly; 18+ adults excluded via PEDIATRIC_ENVELOPE_0_17)",
        "methodological_note": "SIH/SUS RD microdata predominantly encodes COVID-19 via B34.2 rather than WHO U07.1/U07.2; both are audited transparently across DIAG_PRINC and DIAGSEC1..9.",
        "pediatric_envelope": env_stats,
        "pediatric_denominator_aihs": int(len(pediatric_df)),
        "b342_primary_pediatric_aihs": int(b342_primary.sum()),
        "b342_secondary_pediatric_aihs": int((~b342_primary & b342_sec).sum()),
        "u071_u072_primary_or_secondary_aihs": int((u07_primary | u07_sec).sum()),
        "total_pediatric_covid_union_aihs": int(len(covid_df)),
        "total_pediatric_covid_public_cell": make_cell(int(len(covid_df))),
        "by_age_stratum_public": age_breakdown,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "study_c_covid19_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary
