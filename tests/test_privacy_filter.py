"""Automated tests for Axis II: Child & Adolescent Privacy Filter (<5 suppression & zero PII leaks)."""

import json
from pathlib import Path

from src.privacy_filter import (
    LEGAL_BASIS_REFERENCES,
    SMALL_CELL_THRESHOLD,
    apply_complementary_suppression_row,
    apply_public_privacy_filter,
    audit_public_artifact_privacy,
    enforce_anti_quasi_id_gate,
    make_cell,
)


def test_small_cell_and_complementary_suppression_rules() -> None:
    assert SMALL_CELL_THRESHOLD == 5
    assert make_cell(0)["suppressed"] is False
    assert make_cell(0)["display"] == "0"
    assert make_cell(3)["suppressed"] is True
    assert make_cell(3)["display"] == "<5"
    assert make_cell(3)["count"] is None

    # Only 1 cell <5 (val=2) triggers complementary suppression on next smallest positive cell (val=6)
    row = apply_complementary_suppression_row([0, 2, 6, 20])
    assert row[0]["suppressed"] is False
    assert row[1]["suppressed"] is True
    assert row[1]["suppressionReason"] == "small_cell"
    assert row[2]["suppressed"] is True
    assert row[2]["suppressionReason"] == "complementary"
    assert row[3]["suppressed"] is False


def test_apply_public_privacy_filter_strips_all_row_level_and_redacts_small_cells() -> None:
    raw_snapshot = {
        "epidemiological_analytics": {
            "research_explorer_records": [{"recordRef": "EX-001", "nascYm": "2024-01", "cnes": "2149999"}],
            "clinical_plausibility": {
                "total_flagged_count": 2,
                "flagged_records": [
                    {"alertId": "A1", "ruleId": "AGE_CLINICAL_ANOMALY", "flag": "AGE_CLINICAL_ANOMALY", "nascYm": "2024-01", "cnes": "2149999"}
                ],
            },
            "secondary_chapter_v": {"detail_rows": [{"recordRef": "SC-1"}]},
            "self_harm_x60_x84": {"detail_rows": [{"recordRef": "SH-1"}]},
            "secondary_surveillance": {
                "undetermined_intent_y10_y34": {"detail_rows": [{"recordRef": "UI-1"}]},
                "drug_poisoning_t36_t50": {"detail_rows": [{"recordRef": "DP-1"}]},
            },
            "cid10_semantic": {
                "blocks_summary": [
                    {"block": "F50-F59", "total": 2, "ages": {"0-4": 0, "5-9": 0, "10-14": 2, "15-17": 0}},
                    {"block": "F30-F39", "total": 100, "ages": {"0-4": 1, "5-9": 6, "10-14": 30, "15-17": 63}},
                ],
                "plausibility_by_block": [
                    {"block": "F00-F09", "total": 10, "COMPATIVEL": 2, "ATIPICO": 8, "INCONSISTENCIA_PROVAVEL": 0}
                ],
                "cooccurrence": {"cap_v_with_any_secondary": 1, "cap_v_secondary_pairs": [{"principalBlock": "F10-F19", "secondaryGroup": "V01-Y98", "count": 1}]},
                "f01_audit": {"f01_total_series": 17, "f01_2024_count": 9, "f01_by_year": {"2023": 3, "2024": 9}, "f00_f03_total": 4, "f01_single_cnes_concentration": True},
            },
        }
    }
    pub = apply_public_privacy_filter(raw_snapshot)
    dumped = json.dumps(pub, ensure_ascii=False)

    assert pub["privacy_governance"]["environment"] == "PUBLIC_AGGREGATED"
    assert pub["privacy_governance"]["small_cell_threshold"] == 5
    assert any("15.211/2025" in ref for ref in LEGAL_BASIS_REFERENCES)
    assert '"nascYm": "2024-01"' not in dumped
    assert '"cnes": "2149999"' not in dumped
    assert '"recordRef": "EX-001"' not in dumped

    sem = pub["epidemiological_analytics"]["cid10_semantic"]
    assert sem["blocks_summary"][0]["total"] is None
    assert sem["blocks_summary"][0]["public_total"]["display"] == "<5"
    assert sem["cooccurrence"]["cap_v_with_any_secondary"] is None
    assert sem["f01_audit"]["f01_by_year"]["2023"] is None
    assert sem["f01_audit"]["f00_f03_total"] is None
    assert sem["f01_audit"]["f01_single_establishment_anonymized"] is True

    # Double application must remain strictly idempotent (never turn suppressed <5 cells back into "0")
    pub2 = apply_public_privacy_filter(pub)
    sem2 = pub2["epidemiological_analytics"]["cid10_semantic"]
    assert sem2["blocks_summary"][0]["public_total"]["display"] == "<5"
    assert sem2["blocks_summary"][0]["public_total"]["suppressed"] is True
    assert pub2["epidemiological_analytics"]["clinical_plausibility"]["rule_summary_public"][0]["display"] == "<5"


def test_public_html_and_markdown_reports_pass_privacy_audit() -> None:
    for rel in (
        "index.html",
        "docs/clinical_plausibility_audit_2024.md",
        "docs/clinical_plausibility_audit_2015_2025.md",
        "docs/CID10_SEMANTIC_AND_F01_REPORT.md",
    ):
        txt = Path(rel).read_text(encoding="utf-8")
        assert audit_public_artifact_privacy(txt) == [], f"Privacy finding in {rel}"


def test_privacy_shield_barrier_blocks_quasi_id_k_lt_5() -> None:
    """PRIVACY_SHIELD_BARRIER fails closed on k < 5 quasi-identifier classes or leaked public patterns."""
    import pandas as pd
    import pytest

    unsafe_df = pd.DataFrame(
        [
            {"competency": "2024-01", "dt_inter": "2024-01-05", "dt_saida": "2024-01-07", "idade_anos": 14.0, "sex_code": "1", "diag_princ": "F329", "cnes_code": "2149999"},
            {"competency": "2024-01", "dt_inter": "2024-01-05", "dt_saida": "2024-01-07", "idade_anos": 14.0, "sex_code": "1", "diag_princ": "F329", "cnes_code": "2149999"},
        ]
    )
    with pytest.raises(PermissionError, match="PRIVACY_SHIELD_BARRIER"):
        enforce_anti_quasi_id_gate({"safe": True}, df_candidate=unsafe_df)

    with pytest.raises(PermissionError, match="PRIVACY_SHIELD_BARRIER"):
        enforce_anti_quasi_id_gate('{"nascYm": "2010-05"}')

    res = enforce_anti_quasi_id_gate({"aggregated_total": 407, "suppressed": "<5"})
    assert res["passed"] is True
