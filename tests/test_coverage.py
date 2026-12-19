import json
from pathlib import Path

from acquisition.services.coverage_checker import (
    STATUS_AVAILABLE_UNVALIDATED,
    STATUS_AVAILABLE_VALIDATED,
    STATUS_INTEGRITY_FAILED,
    STATUS_MISSING_FILE,
    STATUS_PENDING_VERIFICATION,
    build_coverage_matrix,
)
from acquisition.services.integrity_checker import compute_sha256


class _FakeFTP:
    def __init__(self, *args, **kwargs):
        pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        return False

    def login(self):
        return "230 Logged in"

    def cwd(self, directory: str):
        return f"250 CWD {directory}"

    def nlst(self):
        # 2024-02 available remotely, 2024-03 absent remotely
        return ["RDMG2401.dbc", "RDMG2402.dbc"]


def _write_temp_config(tmp_path: Path, raw_dir: Path, logs_dir: Path) -> Path:
    cfg = tmp_path / "config.yaml"
    cfg.write_text(
        f"""
acquisition:
  raw_dir: "{raw_dir.as_posix()}"
  processed_dir: "{(tmp_path / 'processed').as_posix()}"
  validated_dir: "{(tmp_path / 'validated').as_posix()}"
  logs_dir: "{logs_dir.as_posix()}"
  default_uf: "MG"
  pilot_approved: true
  full_extraction_enabled: false
scope:
  municipality_ibge_code: "314330"
  period_start_year: 2024
  period_end_year: 2024
""".strip(),
        encoding="utf-8",
    )
    return cfg


def test_coverage_matrix_distinguishes_all_five_statuses(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw"
    logs_dir = tmp_path / "logs"
    raw_dir.mkdir()
    logs_dir.mkdir()

    # 1. Validated file (2024-01)
    f_val = raw_dir / "RDMG2401.dbc"
    f_val.write_bytes(b"valid-dbc-bytes-1")
    sha_val = compute_sha256(f_val)
    (raw_dir / "RDMG2401.dbc.meta.json").write_text(json.dumps({"sha256": sha_val}), encoding="utf-8")

    # 2. Local unvalidated file (2024-04)
    f_unval = raw_dir / "RDMG2404.dbc"
    f_unval.write_bytes(b"valid-dbc-bytes-4")

    # 3. Local file with failing integrity (empty 0-byte 2024-05)
    f_bad = raw_dir / "RDMG2405.dbc"
    f_bad.write_bytes(b"")

    # Record only 2024-01 as passed in history
    (logs_dir / "execution_history.jsonl").write_text(
        json.dumps(
            {
                "execution_id": "exec-test-1",
                "competency": "2024-01",
                "source_file": str(f_val),
                "source_sha256": sha_val,
                "validation_status": "PASSED",
                "reconciliation": {"reconciliation_balanced": True},
            }
        )
        + "\n",
        encoding="utf-8",
    )

    cfg = _write_temp_config(tmp_path, raw_dir, logs_dir)
    rep = build_coverage_matrix(
        config_path=cfg,
        uf="MG",
        check_remote=True,
        verify_decompress=False,
        write_artifacts=True,
        json_out_path=logs_dir / "cov.json",
        md_out_path=tmp_path / "cov.md",
        ftp_factory=_FakeFTP,
    )

    by_comp = {e["competency"]: e for e in rep["entries"]}
    assert rep["total_competencies"] == 12
    assert rep["mode3_locked"] is True
    assert rep["full_series_complete"] is False
    assert by_comp["2024-01"]["coverage_status"] == STATUS_AVAILABLE_VALIDATED
    assert by_comp["2024-04"]["coverage_status"] == STATUS_AVAILABLE_UNVALIDATED
    assert by_comp["2024-05"]["coverage_status"] == STATUS_INTEGRITY_FAILED
    assert by_comp["2024-02"]["coverage_status"] == STATUS_PENDING_VERIFICATION  # remote listed, not downloaded
    assert by_comp["2024-03"]["coverage_status"] == STATUS_MISSING_FILE
    assert (logs_dir / "cov.json").exists()
    assert (tmp_path / "cov.md").exists()


def test_real_project_config_builds_132_competencies_offline(tmp_path: Path) -> None:
    rep = build_coverage_matrix(
        config_path=Path("config/project_config.yaml"),
        uf="MG",
        check_remote=False,
        write_artifacts=True,
        json_out_path=tmp_path / "cov.json",
        md_out_path=tmp_path / "cov.md",
    )
    assert rep["period"] == "2015-2025"
    assert rep["total_competencies"] == 132
    assert rep["mode3_locked"] is False
    has_local_raw = Path("data/raw/sihsus").exists() and any(Path("data/raw/sihsus").glob("*.dbc"))
    if has_local_raw:
        if rep["counts"][STATUS_AVAILABLE_VALIDATED] == 132:
            assert rep["full_series_complete"] is True
        assert rep["counts"][STATUS_AVAILABLE_VALIDATED] >= 1
        assert "2024-01" in rep["validated_competencies"]
    else:
        # Clean CI checkouts omit gitignored 1.07 GB raw DATASUS DBCs
        assert rep["full_series_complete"] is False
