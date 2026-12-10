"""Tests for Stage 1 transformation rules, age strata, ICD-10 mapping, and rejected rows."""

import pandas as pd

from src.transform_clean import assign_age_stratum, map_icd10_group, transform_with_rejected


def test_age_strata_boundaries() -> None:
    assert assign_age_stratum(0) == "< 1 year"
    assert assign_age_stratum(1) == "1 to 4 years"
    assert assign_age_stratum(4) == "1 to 4 years"
    assert assign_age_stratum(5) == "5 to 9 years"
    assert assign_age_stratum(10) == "10 to 14 years"
    assert assign_age_stratum(15) == "15 to 17 years"
    assert assign_age_stratum(17) == "15 to 17 years"
    assert assign_age_stratum(18) is None


def test_icd10_mapping_ignores_tbd_placeholder() -> None:
    groups = {"mental": ["TBD_IN_PILOT"], "depressive": ["F32", "F33"]}
    assert map_icd10_group("f321", groups) == "depressive"
    assert map_icd10_group("Z00", groups) == "other_or_unmapped"


def test_age_strata_and_cod_idade_normalization() -> None:
    df = pd.DataFrame(
        [
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "1", "COD_IDADE": "2", "IDADE": "18", "DT_INTER": "20240105", "DT_SAIDA": "20240108", "IDENT": "1"},
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "3", "COD_IDADE": "3", "IDADE": "8", "DT_INTER": "20240105", "DT_SAIDA": "20240108", "IDENT": "1"},
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "1", "COD_IDADE": "4", "IDADE": "15", "DT_INTER": "20240105", "DT_SAIDA": "20240108", "IDENT": "1"},
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "3", "COD_IDADE": "5", "IDADE": "3", "DT_INTER": "20240105", "DT_SAIDA": "20240108", "IDENT": "1"},
        ]
    )
    clean, rejected, _ = transform_with_rejected(df, munic_res_code="314330", group_prefixes={"depressive_episodes": ["F32"]})
    assert len(clean) == 3
    assert list(clean["FAIXA_ETARIA"]) == ["< 1 year", "< 1 year", "15 to 17 years"]
    assert len(rejected) == 1
    assert rejected.iloc[0]["REJECTION_REASON"] == "AGE_OUT_OF_RANGE_OR_INVALID"


def test_transform_with_rejected_tracks_all_exclusion_reasons() -> None:
    df = pd.DataFrame(
        [
            {  # Valid
                "MUNIC_RES": "314330",
                "DIAG_PRINC": "F320",
                "SEXO": "1",
                "IDADE": "12",
                "DT_INTER": "2024-02-01",
                "DT_SAIDA": "2024-02-05",
                "IDENT": "1",
            },
            {  # Wrong municipality
                "MUNIC_RES": "310620",
                "DIAG_PRINC": "F320",
                "SEXO": "1",
                "IDADE": "12",
                "DT_INTER": "2024-02-01",
                "DT_SAIDA": "2024-02-05",
                "IDENT": "1",
            },
            {  # Age >= 18
                "MUNIC_RES": "314330",
                "DIAG_PRINC": "F320",
                "SEXO": "1",
                "IDADE": "19",
                "DT_INTER": "2024-02-01",
                "DT_SAIDA": "2024-02-05",
                "IDENT": "1",
            },
            {  # Discharge before admission
                "MUNIC_RES": "314330",
                "DIAG_PRINC": "F320",
                "SEXO": "1",
                "IDADE": "14",
                "DT_INTER": "2024-02-10",
                "DT_SAIDA": "2024-02-05",
                "IDENT": "1",
            },
        ]
    )

    clean, rejected, audit = transform_with_rejected(
        df, munic_res_code="314330", group_prefixes={"depressive": ["F32"]}
    )
    assert len(clean) == 1
    assert len(rejected) == 3
    assert set(rejected["REJECTION_REASON"]) == {
        "MUNIC_RES_MISMATCH",
        "AGE_OUT_OF_RANGE_OR_INVALID",
        "INVALID_OR_INCONSISTENT_DATES",
    }
    assert audit["rejected_rows"] == 3
    assert audit["rejected_stage_1_geography"] == 1
    assert audit["rejected_stage_2_age"] == 1
    assert audit["rejected_stage_3_dates"] == 1
    assert audit["rejected_target_municipality"] == 2
    assert audit["reconciliation_balanced"] is True


def test_reconciliation_handles_multi_reason_without_double_counting() -> None:
    df = pd.DataFrame(
        [
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "1", "COD_IDADE": "4", "IDADE": "15", "DT_INTER": "20240105", "DT_SAIDA": "20240107", "IDENT": "1"},
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "3", "COD_IDADE": "4", "IDADE": "25", "DT_INTER": "20240110", "DT_SAIDA": "20240105", "IDENT": "1"},  # fails age AND dates
            {"MUNIC_RES": "310620", "DIAG_PRINC": "F320", "SEXO": "1", "COD_IDADE": "4", "IDADE": "30", "DT_INTER": "20240105", "DT_SAIDA": "20240108", "IDENT": "1"},  # fails geo AND age
        ]
    )
    clean, rejected, audit = transform_with_rejected(
        df,
        munic_res_code="314330",
        group_prefixes={
            "depressive_episodes": ["F32", "F33"],
            "mood_disorders": ["F30", "F31", "F34", "F38", "F39"],
            "mental_behavioral_disorders": ["F"],
        },
    )
    assert len(clean) == 1
    assert len(rejected) == 2  # Never double-counted as > 2 unique rejected records
    assert audit["rejected_rows"] == 2
    assert audit["rejected_stage_1_geography"] == 1
    assert audit["rejected_stage_2_age"] == 1
    assert audit["rejected_stage_3_dates"] == 0
    assert audit["rejected_target_municipality"] == 1
    assert audit["multiple_rejection_records_total"] == 2
    assert audit["multiple_rejection_records_target"] == 1
    assert audit["reconciliation_balanced"] is True
    assert "AGE_OUT_OF_RANGE_OR_INVALID|INVALID_OR_INCONSISTENT_DATES" in set(rejected["ALL_REJECTION_REASONS"])


def test_stage_3_dates_and_stage_4_quality_categories_reconcile() -> None:
    df = pd.DataFrame(
        [
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "1", "COD_IDADE": "4", "IDADE": "14", "DT_INTER": "20240105", "DT_SAIDA": "20240107", "IDENT": "1"},
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "3", "COD_IDADE": "4", "IDADE": "12", "DT_INTER": "invalid", "DT_SAIDA": "20240107", "IDENT": "1"},
            {"MUNIC_RES": "314330", "DIAG_PRINC": "F320", "SEXO": "1", "COD_IDADE": "4", "IDADE": "16", "DT_INTER": "20240112", "DT_SAIDA": "20240107", "IDENT": "1"},
            {"MUNIC_RES": "314330", "DIAG_PRINC": "", "SEXO": "3", "COD_IDADE": "4", "IDADE": "10", "DT_INTER": "20240105", "DT_SAIDA": "20240107", "IDENT": "1"},
        ]
    )
    clean, rejected, audit = transform_with_rejected(df, munic_res_code="314330")
    assert len(clean) == 1
    assert len(rejected) == 3
    assert audit["rejected_stage_3_dates"] == 2
    assert audit["rejected_stage_4_quality"] == 1
    assert audit["date_diagnostics"]["target_missing_or_unparseable"] == 1
    assert audit["date_diagnostics"]["target_discharge_before_admission"] == 1
    assert audit["exclusion_categories"]["C_dates"] == 2
    assert audit["exclusion_categories"]["D_data_integrity_quality"] == 1
    assert audit["reconciliation_balanced"] is True
