"""Automated tests for Historical Diary Consolidation, Privacy & Permanent Sync Protocol."""

from pathlib import Path

from src.privacy_filter import audit_public_artifact_privacy


def test_diary_and_sync_protocol_files_exist_and_are_privacy_clean() -> None:
    targets = (
        Path(".agent/rules/diary-sync-protocol.md"),
        Path("docs/DIARY_SYNC_PROTOCOL.md"),
        Path("docs/AUTHOR_DEVELOPMENT_DIARY.md"),
        Path("docs/BUILD_JOURNAL.md"),
    )
    for p in targets:
        assert p.exists(), f"Missing diary/protocol file: {p}"
        txt = p.read_text(encoding="utf-8")
        assert len(txt) > 500
        assert audit_public_artifact_privacy(txt) == []
        assert "C:\\Users\\" not in txt
        assert "c:\\Users\\" not in txt


def test_author_diary_preserves_provenance_revisions_and_v4_1_facts() -> None:
    diary = Path("docs/AUTHOR_DEVELOPMENT_DIARY.md").read_text(encoding="utf-8")
    for marker in (
        "Registro original do autor",
        "Registro técnico verificado",
        "Reconstrução retrospectiva",
        "Limitação documental",
        "Memória Histórica & Revisões de Decisões",
        "cd2fa3f",
        "F012",
        "17",
        "<5",
        "SQL == Python",
        "v4.1.0",
        "2026-11-28",
        "2026-12-14",
    ):
        assert marker in diary, f"Missing marker in AUTHOR_DEVELOPMENT_DIARY.md: {marker}"


def test_permanent_sync_protocol_and_pr_template_enforced() -> None:
    rule = Path(".agent/rules/diary-sync-protocol.md").read_text(encoding="utf-8")
    proto = Path("docs/DIARY_SYNC_PROTOCOL.md").read_text(encoding="utf-8")
    pr_tpl = Path(".github/pull_request_template.md").read_text(encoding="utf-8")

    assert "trigger: always_on" in rule
    assert "13 Mandatory Relevance Triggers" in rule
    assert "13 Gatilhos Obrigatórios" in proto
    assert "audit_public_artifact_privacy" in rule
    assert "AUTHOR_DEVELOPMENT_DIARY.md" in pr_tpl


def test_workspace_build_journal_integrates_v4_1_without_duplication() -> None:
    shell_js = Path("assets/js/workspace-shell.js").read_text(encoding="utf-8")
    idx_end = shell_js.index("if (key === 'harness-overview'")
    bj_block = shell_js[shell_js.index("if (key === 'build-journal')") : idx_end]

    assert "8 · 2026-12-14 (v4.1)" in bj_block
    assert "AUTHOR_DEVELOPMENT_DIARY.md" in bj_block
    assert "DIARY_SYNC_PROTOCOL.md" in bj_block
    assert "<details" in bj_block
    assert "63 pytest" not in bj_block
    assert "AUTHORIZE_FULL_2015_2025" not in shell_js
