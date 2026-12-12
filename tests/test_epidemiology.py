"""Automated tests for epidemiological expansion dimensions and DIAS_PERM analytics."""

import pandas as pd

from src.epidemiological_analytics import compute_epidemiological_expansion


def test_epidemiological_expansion_full_synthetic_dimensions_and_overlap() -> None:
    # Controlled synthetic fixture exercising multi-secondary codes, X60-X84 Groups A/B,
    # missing age/LOS values, zero-day stays, and non-double-counting unique AIH logic.
    df = pd.DataFrame(
        [
            {
                "N_AIH": "A1",
                "DIAG_PRINC": "F322",
                "DIAG_SECUN": "0000",
                "DIAGSEC1": "F410",
                "DIAGSEC2": "",
                "FAIXA_ETARIA": "15 to 17 years",
                "DIAS_PERM": 4,
                "DT_INTER": "20240101",
                "DT_SAIDA": "20240105",
            },
            {
                "N_AIH": "A2",
                "DIAG_PRINC": "F310",
                "DIAG_SECUN": "0000",
                "DIAGSEC1": "",
                "DIAGSEC2": "",
                "FAIXA_ETARIA": "10 to 14 years",
                "DIAS_PERM": 0,
                "DT_INTER": "20240102",
                "DT_SAIDA": "20240102",
            },
            {
                "N_AIH": "A3",
                "DIAG_PRINC": "J189",  # non-Chapter V principal
                "DIAG_SECUN": "0000",
                "DIAGSEC1": "F329",  # multiple Chapter V secondary codes on same AIH!
                "DIAGSEC2": "F419",
                "FAIXA_ETARIA": "15 to 17 years",
                "DIAS_PERM": 6,
                "DT_INTER": "20240101",
                "DT_SAIDA": "20240107",
            },
            {
                "N_AIH": "A4",
                "DIAG_PRINC": "T390",
                "DIAG_SECUN": "0000",
                "DIAGSEC1": "X600",  # Group A: X60-X84 with Chapter V in DIAGSEC2
                "DIAGSEC2": "F320",
                "FAIXA_ETARIA": "15 to 17 years",
                "DIAS_PERM": 2,
                "DT_INTER": "20240105",
                "DT_SAIDA": "20240107",
            },
            {
                "N_AIH": "A5",
                "DIAG_PRINC": "X700",  # Group B: X60-X84 without identified Chapter V
                "DIAG_SECUN": "0000",
                "DIAGSEC1": "W199",
                "DIAGSEC2": "",
                "FAIXA_ETARIA": "10 to 14 years",
                "DIAS_PERM": None,  # Missing length of stay
                "DT_INTER": "20240108",
                "DT_SAIDA": "20240110",
            },
            {
                "N_AIH": "A6",
                "DIAG_PRINC": "A09",
                "DIAG_SECUN": "0000",
                "DIAGSEC1": "",
                "DIAGSEC2": "",
                "FAIXA_ETARIA": None,  # Missing age classification
                "DIAS_PERM": 3,
                "DT_INTER": "20240101",
                "DT_SAIDA": "20240104",
            },
        ]
    )

    res = compute_epidemiological_expansion(df)
    assert res["total_accepted_aihs"] == 6
    assert res["unique_n_aih_count"] == 6

    capv = res["chapter_v_by_age"]
    assert capv["total_chapter_v_primary_aihs"] == 2
    assert capv["reconciled"] is True
    by_sub = {s["subgroupKey"]: s["total"] for s in capv["subgroups"]}
    assert by_sub == {
        "depressive_episodes": 1,
        "mood_disorders": 1,
        "mental_behavioral_disorders": 0,
    }

    sec = res["secondary_chapter_v"]
    # A3 and A4 are non-Chapter-V primary AIHs with secondary Chapter V codes (A3 counted ONCE despite F329+F419!)
    assert sec["secondary_chapter_v_aih_count"] == 2
    assert sec["secondary_non_chapter_v_count"] == 1  # A5 (W199)
    assert sec["no_secondary_recorded_count"] == 1  # A6
    assert sec["reconciled_remaining_partition"] is True
    assert sec["principal_vs_secondary_comparison"]["any_chapter_v_unique_aihs"] == 4

    xh = res["self_harm_x60_x84"]
    assert xh["total_self_harm_aihs"] == 2
    groups = {g["group"]: g["count"] for g in xh["groups"]}
    assert groups == {"A": 1, "B": 1, "C": 0}
    assert xh["position_counts"] == {"principal": 1, "secondary": 1, "associated": 0}

    los = res["length_of_stay"]
    assert los["dias_perm_available"] is True
    cohorts = los["cohorts"]
    assert cohorts["principal_chapter_v"]["valid_los_count"] == 2
    assert cohorts["principal_chapter_v"]["mean_days"] == 2.0  # (4 + 0) / 2
    assert cohorts["secondary_chapter_v"]["valid_los_count"] == 2
    assert cohorts["secondary_chapter_v"]["mean_days"] == 4.0  # (6 + 2) / 2
    assert cohorts["any_chapter_v_unique"]["valid_los_count"] == 4
    assert cohorts["self_harm_without_chapter_v"]["missing_or_invalid_los_count"] == 1

    rec = res["reconciliation"]
    assert rec["total_accepted_aihs"] == 6
    assert rec["any_chapter_v_unique_aihs"] == 4
    assert rec["overlap_x60_x84_and_secondary_chapv"] == 1  # A4
    assert rec["valid_los_aihs"] == 5
    assert rec["missing_or_invalid_los_aihs"] == 1
    assert rec["missing_or_unclassifiable_age_aihs"] == 1
    assert rec["reconciliation_consistent"] is True


def test_x60_x84_group_c_when_secondary_schema_unavailable_and_missing_diag() -> None:
    df = pd.DataFrame(
        [
            {"N_AIH": "X1", "DIAG_PRINC": "X800", "FAIXA_ETARIA": "15 to 17 years"},
            {"N_AIH": "M1", "DIAG_PRINC": None, "FAIXA_ETARIA": "10 to 14 years"},
        ]
    )
    res = compute_epidemiological_expansion(df)
    groups = {g["group"]: g["count"] for g in res["self_harm_x60_x84"]["groups"]}
    assert groups == {"A": 0, "B": 0, "C": 1}
    assert res["length_of_stay"]["dias_perm_available"] is False
    assert res["reconciliation"]["missing_principal_diag_aihs"] == 1
    assert res["reconciliation"]["reconciliation_consistent"] is True
