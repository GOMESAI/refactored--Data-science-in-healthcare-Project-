"""Automated tests for 12-month annual SIH/SUS aggregation, highlights, and controlled workflow."""

from pathlib import Path

import pandas as pd

from acquisition.services.acquisition_service import run_annual_cohort_extraction
from src.annual_analytics import compute_annual_analytics


def _row(n_aih: str, diag: str, age_label: str, los: int = 3) -> dict:
    return {
        "N_AIH": n_aih,
        "DIAG_PRINC": diag,
        "DIAG_SECUN": "0000",
        "DIAGSEC1": "",
        "FAIXA_ETARIA": age_label,
        "DIAS_PERM": los,
        "DT_INTER": "20240101",
        "DT_SAIDA": f"202401{1 + los:02d}",
    }


def test_compute_annual_analytics_month_by_month_and_highlights() -> None:
    payloads = [
        {
            "month": 1,
            "competency": "2024-01",
            "validated_df": pd.DataFrame(
                [
                    _row("101", "F322", "10 to 14 years", 4),
                    _row("102", "J189", "< 1 year", 2),
                ]
            ),
            "audit": {
                "raw_rows": 10,
                "after_munic_res_filter": 4,
                "rejected_stage_1_geography": 6,
                "rejected_stage_2_age": 2,
                "rejected_target_municipality": 2,
                "rejected_rows": 8,
                "reconciliation_balanced": True,
            },
            "execution_id": "exec-jan",
        },
        {
            "month": 5,
            "competency": "2024-05",
            "validated_df": pd.DataFrame(
                [
                    _row("501", "F329", "15 to 17 years", 5),
                    _row("502", "F329", "15 to 17 years", 3),
                    _row("503", "F200", "15 to 17 years", 8),
                    _row("504", "A09", "1 to 4 years", 1),
                    _row("505", "J129", "< 1 year", 2),
                    _row("506", "K359", "< 1 year", 3),
                ]
            ),
            "audit": {
                "raw_rows": 20,
                "after_munic_res_filter": 10,
                "rejected_stage_1_geography": 10,
                "rejected_stage_2_age": 4,
                "rejected_target_municipality": 4,
                "rejected_rows": 14,
                "reconciliation_balanced": True,
            },
            "execution_id": "exec-may",
        },
    ]

    annual = compute_annual_analytics(payloads, year=2024, uf="MG")
    assert annual["months_expected"] == 12
    assert annual["months_validated"] == 2
    assert annual["coverage_complete_for_year"] is False
    assert len(annual["monthly_series"]) == 12

    rec = annual["reconciliation_annual"]
    assert rec["raw_rows"] == 30
    assert rec["after_munic_res"] == 14
    assert rec["final_validated"] == 8
    assert rec["unique_n_aih_across_months"] == 8
    assert rec["cross_month_repeated_n_aih_count"] == 0
    assert rec["reconciliation_balanced"] is True

    hl = annual["highlights"]
    assert hl["peak_month_chapter_v"]["competency"] == "2024-05"
    assert hl["peak_month_chapter_v"]["chapter_v_aihs"] == 3
    assert hl["peak_month_all_pediatric"]["competency"] == "2024-05"
    assert hl["peak_month_all_pediatric"]["accepted_aihs"] == 6

    assert hl["dominant_age_group_chapter_v"]["ageEn"] == "15 to 17 years"
    assert hl["dominant_age_group_chapter_v"]["count"] == 3
    assert hl["dominant_age_group_all_pediatric"]["ageEn"] == "< 1 year"

    dom_rank = hl["top_in_dominant_age_group_chapter_v"]
    assert dom_rank["top_category"]["code"] == "F32"
    assert dom_rank["top_category"]["count"] == 2
    assert dom_rank["top_code"]["code"] == "F329"
    assert dom_rank["top_code"]["count"] == 2

    ov_rank = hl["overall_chapter_v_ranking"]
    assert ov_rank["top_category"]["code"] == "F32"
    assert ov_rank["top_category"]["count"] == 3  # F322 + F329 + F329
    assert ov_rank["top_code"]["code"] == "F329"
    assert ov_rank["top_code"]["count"] == 2


def test_run_annual_cohort_respects_mode3_lock_and_builds_report(tmp_path: Path, monkeypatch) -> None:
    cfg_dir = tmp_path / "config"
    cfg_dir.mkdir(parents=True)
    raw_dir = tmp_path / "data" / "raw" / "sihsus"
    val_dir = tmp_path / "data" / "validated"
    proc_dir = tmp_path / "data" / "processed"
    logs_dir = tmp_path / "logs"
    raw_dir.mkdir(parents=True)
    val_dir.mkdir(parents=True)
    proc_dir.mkdir(parents=True)
    logs_dir.mkdir(parents=True)

    # One real-format synthetic DBC file for Jan; remaining 11 stay pending (download_missing=False)
    (raw_dir / "RDMG2401.dbc").write_bytes(b"fake-dbc-jan")

    cfg = cfg_dir / "project_config.yaml"
    cfg.write_text(
        f"""
acquisition:
  raw_dir: "{raw_dir.as_posix()}"
  processed_dir: "{proc_dir.as_posix()}"
  validated_dir: "{val_dir.as_posix()}"
  logs_dir: "{logs_dir.as_posix()}"
  default_uf: "MG"
  annual_pilot_year: 2024
  pilot_approved: true
  full_extraction_enabled: false
scope:
  municipality_ibge_code: "314330"
  age_min: 0
  age_max: 17
  period_start_year: 2015
  period_end_year: 2025
""".strip(),
        encoding="utf-8",
    )

    monkeypatch.chdir(tmp_path)

    fake_raw_df = pd.DataFrame(
        [
            {
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "DIAG_PRINC": "F329",
                "DIAG_SECUN": "0000",
                "DIAGSEC1": "",
                "SEXO": "3",
                "IDADE": "16",
                "COD_IDADE": "4",
                "DT_INTER": "20240105",
                "DT_SAIDA": "20240109",
                "DIAS_PERM": "4",
                "VAL_TOT": "500.00",
                "IDENT": "1",
                "N_AIH": "999001",
            }
        ]
    )

    monkeypatch.setattr(
        "acquisition.services.acquisition_service.validate_dbc_file",
        lambda path, verify_decompress=True: type(
            "R", (), {"valid": True, "error": None, "size_bytes": 12, "sha256": "abc123"}
        )(),
    )
    monkeypatch.setattr(
        "acquisition.services.acquisition_service.read_dbc_to_dataframe",
        lambda path: fake_raw_df.copy(),
    )

    res = run_annual_cohort_extraction(
        uf="MG",
        year=2024,
        months=[1, 2],
        download_missing=False,
        config_path=cfg,
        dashboard_paths=None,
    )
    assert res["year"] == 2024
    assert res["annual_analytics"]["months_validated"] == 1
    assert res["annual_analytics"]["highlights"]["overall_chapter_v_ranking"]["top_code"]["code"] == "F329"
    assert Path(res["annual_report_path"]).exists()
    assert (val_dir / "RDMG2024_annual_validated.parquet").exists()
