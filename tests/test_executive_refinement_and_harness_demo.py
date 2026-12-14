"""Automated tests for Axis III/IV/VI: Executive 6Q, Operational Harness Sandbox & Auditable Inventory."""

import json
from pathlib import Path

from src.audit_inventory import build_auditable_inventory


def test_executive_sixq_and_semantic_route_present_in_workspace_shell() -> None:
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    assert "renderExecutiveSixQSummary" in shell_js
    assert "renderSemanticCid10Html" in shell_js
    assert "privacy-cell-suppressed" in shell_js
    assert "AUTHORIZE_FULL_2015_2025" not in shell_js


def test_operational_harness_9_stage_sandbox_present_in_html() -> None:
    html = Path("index.html").read_text(encoding="utf-8")
    for expected in (
        'id="harnessOpSandbox"',
        'id="harnessOpStageCard"',
        "PASS_VALID",
        "FAIL_CORRUPT_DBC",
        "FAIL_DUP_SHA256",
        "WARN_DATE_AGE",
        'id="opNextStepBtn"',
        'id="opRunAllBtn"',
        'id="opResetBtn"',
        "SYNTHETIC DEMO ONLY",
        'id="epiSemanticCid10Section"',
    ):
        assert expected in html


def test_auditable_inventory_manifest_builder(tmp_path: Path) -> None:
    out_path = tmp_path / "inventory.json"
    inv = build_auditable_inventory(root_dir=Path("."), out_path=out_path)
    assert out_path.exists()
    assert inv["versioned_artifact_count"] >= 20
    parsed = json.loads(out_path.read_text(encoding="utf-8"))
    assert parsed["versioned_artifact_count"] >= 20
    assert parsed["restricted_local_boundary_count"] == 3
    assert any(x["path"] == "src/privacy_filter.py" and x["status"] == "Aprovado" for x in parsed["versioned_artifacts"])
    assert any(x["path"] == "data/validated/" and x["publishable"] is False for x in parsed["restricted_non_publishable_boundaries"])
