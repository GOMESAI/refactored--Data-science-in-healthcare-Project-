"""Automated checks for v5.1.0 Luminous Cover, International SVG Symbols, and Symmetric Study A/B/C Hub."""

import json
from pathlib import Path
import re


def test_niche_icons_are_csp_safe_inline_svgs_with_zero_external_media() -> None:
    src = Path("assets/js/niche-icons.js").read_text(encoding="utf-8")
    for fn_name in ("mentalHealth", "scorpionism", "covid19", "shieldPediatric", "bronzeRepo", "menuGate"):
        assert f"{fn_name}(" in src
    # Strictly prohibit external image/GIF URLs (allow only standard SVG XML namespace URI)
    cleaned = src.replace('xmlns="http://www.w3.org/2000/svg"', "")
    assert re.search(r"https?://", cleaned) is None
    assert ".gif" not in src.lower()
    assert 'aria-label=' in src and 'role="img"' in src


def test_niche_data_matches_verified_study_b_and_c_artifacts_when_present() -> None:
    src = Path("assets/js/niche-icons.js").read_text(encoding="utf-8")
    for token in ("primaryAihs: 416", "secondaryX22: 248", "pairedT632X22: 223", "meanLosDays: 1.88", "b342Primary: 123", "b342Secondary: 27", "u071u072Count: 0", "unionTotal: 150"):
        assert token in src, f"Missing verified metric token in niche-icons.js: {token}"

    b_path = Path("data/studies/study_b_scorpionism/study_b_scorpionism_summary.json")
    c_path = Path("data/studies/study_c_covid19/study_c_covid19_summary.json")
    if b_path.exists() and c_path.exists():
        b = json.loads(b_path.read_text(encoding="utf-8"))
        c = json.loads(c_path.read_text(encoding="utf-8"))
        assert b["t632_primary_pediatric_aihs"] == 416
        assert b["x22_secondary_pediatric_aihs"] == 248
        assert b["t632_with_x22_confirmed"] == 223
        assert c["total_pediatric_covid_union_aihs"] == 150
        assert c["u071_u072_primary_or_secondary_aihs"] == 0


def test_three_symmetric_niche_routes_and_zero_stale_fallbacks() -> None:
    nav_js = Path("assets/js/navigation-schema.js").read_text(encoding="utf-8")
    search_js = Path("assets/js/search-index.js").read_text(encoding="utf-8")
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    html = Path("index.html").read_text(encoding="utf-8")

    assert 'src="assets/js/niche-icons.js"' in html
    assert "img-src 'self' data:;" in html

    for rid in ("research/niche-mental-health", "research/niche-scorpionism", "research/niche-covid19"):
        assert rid in nav_js
        assert rid in search_js

    for stale in ("'v4.1.0'", "automatedTestCount || 62", "automatedTestCount || 63", ">75+<"):
        assert stale not in shell_js, f"Stale fallback remained in workspace-shell.js: {stale}"

    for marker in ("ws-cover-aurora", "ws-flow-strip", "ws-niche-grid", "renderNicheHubPage"):
        assert marker in shell_js
