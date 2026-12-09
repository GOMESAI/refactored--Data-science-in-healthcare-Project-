"""Stage 4 (Reproducibility & Quality Verification) tests on synthetic sample records."""

import pandas as pd

from src.quality_checks import check_age_range, check_date_consistency, check_required_columns
from src.transform_clean import assign_age_stratum, transform_admissions


def _sample_synthetic_df() -> pd.DataFrame:
    """Create purely synthetic rows (not real DATASUS data) for unit testing."""
    return pd.DataFrame(
        [
            {
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "DIAG_PRINC": "F322",
                "SEXO": "3",
                "IDADE": "15",
                "DT_INTER": "2024-03-10",
                "DT_SAIDA": "2024-03-14",
                "DIAS_PERM": "4",
                "VAL_TOT": "500.00",
                "IDENT": "1",
            },
            {
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "DIAG_PRINC": "X600",
                "SEXO": "1",
                "IDADE": "22",  # Outside 0-17 target age range (should be filtered out)
                "DT_INTER": "2024-04-01",
                "DT_SAIDA": "2024-04-03",
                "DIAS_PERM": "2",
                "VAL_TOT": "300.00",
                "IDENT": "1",
            },
        ]
    )


def test_required_columns_complete() -> None:
    df = _sample_synthetic_df()
    assert check_required_columns(df) == []


def test_assign_age_stratum_boundaries() -> None:
    assert assign_age_stratum(0) == "< 1 year"
    assert assign_age_stratum(4) == "1 to 4 years"
    assert assign_age_stratum(9) == "5 to 9 years"
    assert assign_age_stratum(14) == "10 to 14 years"
    assert assign_age_stratum(17) == "15 to 17 years"
    assert assign_age_stratum(18) is None


def test_transform_filters_to_target_age_and_valid_dates() -> None:
    raw = _sample_synthetic_df()
    clean, audit = transform_admissions(
        raw,
        munic_res_code="314330",
        group_prefixes={"depressive_episodes": ["F32"], "intentional_self_harm": ["X60"]},
    )
    assert audit["raw_rows"] == 2
    assert audit["after_age_0_17_filter"] == 1
    assert check_age_range(clean) == 0
    assert check_date_consistency(clean) == 0
    assert clean.iloc[0]["FAIXA_ETARIA"] == "15 to 17 years"
    assert clean.iloc[0]["GRUPO_CID10"] == "depressive_episodes"
