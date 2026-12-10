"""Tests for automated validation separating blocking errors from warnings."""

import pandas as pd

from src.validate_data import validate_admissions_dataset


def test_validation_separates_warnings_from_blocking_errors() -> None:
    # Missing supplementary fields + 2025 coverage + multiple IDENT codes -> warnings only, not FAILED
    df = pd.DataFrame(
        [
            {
                "MUNIC_RES": "314330",
                "DIAG_PRINC": "F322",
                "SEXO": "3",
                "IDADE": "15",
                "IDADE_ANOS": 15,
                "DT_INTER": pd.Timestamp("2025-01-10"),
                "DT_SAIDA": pd.Timestamp("2025-01-15"),
                "ANO_INTER": 2025,
                "IDENT": "1",
            },
            {
                "MUNIC_RES": "314330",
                "DIAG_PRINC": "F322",
                "SEXO": "3",
                "IDADE": "15",
                "IDADE_ANOS": 15,
                "DT_INTER": pd.Timestamp("2025-01-15"),
                "DT_SAIDA": pd.Timestamp("2025-01-20"),
                "ANO_INTER": 2025,
                "IDENT": "5",
            },
        ]
    )
    report = validate_admissions_dataset(df, munic_res_code="314330")
    assert report.status == "PASSED_WITH_WARNINGS"
    assert report.errors == []
    assert any("2025" in w for w in report.warnings)
    assert any("IDENT" in w for w in report.warnings)


def test_validation_fails_on_blocking_errors() -> None:
    empty = pd.DataFrame(columns=["MUNIC_RES", "IDADE"])
    report = validate_admissions_dataset(empty)
    assert report.status == "FAILED"
    assert len(report.errors) >= 2


def test_validation_warns_on_negative_los_and_value() -> None:
    df = pd.DataFrame(
        [
            {
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "DIAG_PRINC": "F322",
                "SEXO": "3",
                "IDADE": "15",
                "IDADE_ANOS": 15,
                "DT_INTER": pd.Timestamp("2024-01-10"),
                "DT_SAIDA": pd.Timestamp("2024-01-12"),
                "ANO_INTER": 2024,
                "DIAS_PERM": -1,
                "VAL_TOT": -50.0,
                "IDENT": "1",
            }
        ]
    )
    report = validate_admissions_dataset(df, munic_res_code="314330")
    assert report.status == "PASSED_WITH_WARNINGS"
    assert any("DIAS_PERM" in w for w in report.warnings)
    assert any("VAL_TOT" in w for w in report.warnings)
