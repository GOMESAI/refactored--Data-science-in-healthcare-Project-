"""Study B protocol runner: strictly 0–17 pediatric T63.2 scorpionism + X22 external cause."""

import json
from pathlib import Path
from typing import Any, Dict, List

import pandas as pd

from core.contracts import PEDIATRIC_AGE_STRATA, StudyProtocolSpec, enforce_pediatric_envelope
from src.privacy_filter import apply_complementary_suppression_row, make_cell

SPEC_STUDY_B = StudyProtocolSpec(
    study_id="study_b_scorpionism",
    title_en="Study B · Pediatric Scorpionism Surveillance (0–17y, T63.2 / X22)",
    title_pt="Estudo B · Escorpionismo Pediátrico (0–17a, T63.2 / X22)",
    target_scope_label="Minas Gerais pediatric hospital admissions (0–17 years strictly)",
    icd10_inclusion_rules=["T632 (DIAG_PRINC)"],
    secondary_cause_rules=["X22 (DIAGSEC1..9)"],
    municipality_filter=None,
    allow_adults=False,
)


def _normalize_icd_series(s: pd.Series) -> pd.Series:
    return s.fillna("").astype(str).str.strip().str.upper().str.replace(".", "", regex=False)


def run_study_b(df_input: pd.DataFrame, spec: StudyProtocolSpec, output_dir: Path) -> Dict[str, Any]:
    """Execute Pediatric Scorpionism Study B strictly limited to 0–17 years."""
    pediatric_df, _, env_stats = enforce_pediatric_envelope(df_input)
    diag_princ = _normalize_icd_series(pediatric_df["DIAG_PRINC"])

    sec_cols: List[str] = [f"DIAGSEC{i}" for i in range(1, 10) if f"DIAGSEC{i}" in pediatric_df.columns]
    if sec_cols:
        x22_mask = pd.DataFrame({_c: _normalize_icd_series(pediatric_df[_c]).str.startswith("X22") for _c in sec_cols}).any(axis=1)
    else:
        x22_mask = pd.Series(False, index=pediatric_df.index)

    t632_df = pediatric_df.loc[diag_princ.str.startswith("T632")].copy()
    x22_sec_count = int(x22_mask.sum())
    t632_with_x22 = int((diag_princ.str.startswith("T632") & x22_mask).sum())

    age_raw_counts = [int((t632_df["FAIXA_ETARIA"] == stratum).sum()) for stratum in PEDIATRIC_AGE_STRATA]
    age_suppressed = apply_complementary_suppression_row(age_raw_counts)
    age_breakdown = [
        {"age_stratum": stratum, "count": cell["count"], "display": cell["display"], "suppressed": cell["suppressed"]}
        for stratum, cell in zip(PEDIATRIC_AGE_STRATA, age_suppressed)
    ]

    morte_vals = pd.to_numeric(t632_df.get("MORTE", pd.Series(dtype=object)), errors="coerce").fillna(0)
    deaths_raw = int((morte_vals == 1).sum())
    los_vals = pd.to_numeric(t632_df.get("DIAS_PERM", pd.Series(dtype=object)), errors="coerce").dropna()

    summary = {
        "study_id": spec.study_id,
        "grain_guardrail": "Unique pediatric N_AIH admissions (0–17 years strictly; 18+ adults excluded via PEDIATRIC_ENVELOPE_0_17)",
        "pediatric_envelope": env_stats,
        "pediatric_denominator_aihs": int(len(pediatric_df)),
        "t632_primary_pediatric_aihs": int(len(t632_df)),
        "t632_primary_public_cell": make_cell(int(len(t632_df))),
        "x22_secondary_pediatric_aihs": x22_sec_count,
        "t632_with_x22_confirmed": t632_with_x22,
        "in_hospital_deaths_public_cell": make_cell(deaths_raw),
        "mean_los_days": round(float(los_vals.mean()), 2) if len(los_vals) > 0 else None,
        "by_age_stratum_public": age_breakdown,
    }
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "study_b_scorpionism_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    return summary
