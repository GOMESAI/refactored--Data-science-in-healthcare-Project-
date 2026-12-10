"""Automated tests for Extraction Harness services, modes, duplicates, and logs."""

import io
from pathlib import Path
from unittest.mock import patch

import pandas as pd
import pytest

from acquisition.services.acquisition_service import (
    MODE_MANUAL,
    PIPELINE_VERSION,
    build_official_ftp_url,
    build_rd_filename,
    check_remote_availability,
    download_pilot_competency,
    run_full_extraction,
    run_pilot_extraction,
)
from acquisition.services.file_manager import (
    find_interrupted_executions,
    import_manual_dbc,
    list_raw_dbc_files,
    read_execution_history,
    write_execution_manifest,
)
from acquisition.services.integrity_checker import validate_dbc_file


def test_build_rd_filename_and_url() -> None:
    assert build_rd_filename("mg", 2024, 1) == "RDMG2401.dbc"
    url = build_official_ftp_url("MG", 2024, 1)
    assert url == "ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/RDMG2401.dbc"


def test_build_rd_filename_rejects_invalid_inputs() -> None:
    with pytest.raises(ValueError):
        build_rd_filename("MGG", 2024, 1)
    with pytest.raises(ValueError):
        build_rd_filename("MG", 2024, 13)


def test_manual_import_preserves_original_and_detects_duplicate(tmp_path: Path) -> None:
    src_dir = tmp_path / "source"
    raw_dir = tmp_path / "raw_sihsus"
    src_dir.mkdir()

    fake_dbc = src_dir / "RDMG2401.dbc"
    fake_dbc.write_bytes(b"DBC_SYNTHETIC_BYTES_FOR_HASH_TEST")

    res1 = import_manual_dbc(fake_dbc, raw_dir, competency="2024-01", verify_decompress=False)
    assert res1["status"] == "imported"
    assert fake_dbc.exists()  # Original preserved
    assert Path(res1["imported_path"]).exists()

    res2 = import_manual_dbc(fake_dbc, raw_dir, competency="2024-01", verify_decompress=False)
    assert res2["status"] == "duplicate"
    assert len(list_raw_dbc_files(raw_dir)) == 1


def test_mode3_full_extraction_remains_locked(tmp_path: Path) -> None:
    cfg_file = tmp_path / "project_config.yaml"
    cfg_file.write_text(
        "acquisition:\n  pilot_approved: false\n  full_extraction_enabled: false\n",
        encoding="utf-8",
    )
    with pytest.raises(PermissionError, match="DISABLED"):
        run_full_extraction(cfg_file)


def test_remote_availability_handles_network_error() -> None:
    def failing_ftp(*args, **kwargs):
        raise OSError("Simulated network unreachable")

    res = check_remote_availability("MG", 2024, 1, ftp_factory=failing_ftp)
    assert res["available"] is False
    assert "Simulated network unreachable" in res["error"]


def test_controlled_pilot_download_verifies_size_and_stores_metadata(tmp_path: Path) -> None:
    payload = b"SYNTHETIC_VALID_DBC_PAYLOAD"

    class FakeFTP:
        def __init__(self, *args, **kwargs):
            pass

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return False

        def login(self):
            return "230 OK"

        def cwd(self, path):
            return "250 OK"

        def nlst(self):
            return ["RDMG2401.dbc"]

        def size(self, name):
            return len(payload)

        def retrbinary(self, cmd, callback):
            callback(payload)

    raw_dir = tmp_path / "raw_sihsus"
    res = download_pilot_competency(
        "MG",
        2024,
        1,
        raw_dir=raw_dir,
        verify_decompress=False,
        ftp_factory=FakeFTP,
    )
    assert res["status"] == "downloaded"
    assert Path(res["file_path"]).exists()
    assert (raw_dir / "RDMG2401.dbc.meta.json").exists()


def test_run_pilot_extraction_logs_execution_and_writes_outputs(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw_sihsus"
    proc_dir = tmp_path / "processed"
    val_dir = tmp_path / "validated"
    logs_dir = tmp_path / "logs"
    raw_dir.mkdir()

    dbc_path = raw_dir / "RDMG2401.dbc"
    dbc_path.write_bytes(b"SYNTHETIC_DBC")

    cfg_path = tmp_path / "project_config.yaml"
    cfg_path.write_text(
        f"""
acquisition:
  raw_dir: "{raw_dir.as_posix()}"
  processed_dir: "{proc_dir.as_posix()}"
  validated_dir: "{val_dir.as_posix()}"
  logs_dir: "{logs_dir.as_posix()}"
scope:
  municipality_ibge_code: "314330"
icd10_target_groups:
  depressive_episodes:
    prefixes: ["F32"]
""",
        encoding="utf-8",
    )

    synthetic_df = pd.DataFrame(
        [
            {
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "DIAG_PRINC": "F322",
                "SEXO": "3",
                "IDADE": "14",
                "DT_INTER": "2024-01-10",
                "DT_SAIDA": "2024-01-12",
                "DIAS_PERM": "2",
                "VAL_TOT": "450.00",
                "IDENT": "1",
            },
            {
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "DIAG_PRINC": "F322",
                "SEXO": "1",
                "IDADE": "30",  # Should go to rejected_df
                "DT_INTER": "2024-01-15",
                "DT_SAIDA": "2024-01-16",
                "DIAS_PERM": "1",
                "VAL_TOT": "200.00",
                "IDENT": "1",
            },
        ]
    )

    report_out = tmp_path / "pilot_report.md"
    with patch("acquisition.services.acquisition_service.read_dbc_to_dataframe", return_value=synthetic_df):
        out = run_pilot_extraction(
            dbc_path,
            competency="2024-01",
            mode=MODE_MANUAL,
            config_path=cfg_path,
            verify_decompress=False,
            report_path=report_out,
        )

    assert out["execution"]["records_read"] == 2
    assert out["execution"]["records_processed"] == 1
    assert out["validation"]["status"] == "PASSED"
    assert report_out.exists()
    history = read_execution_history(logs_dir)
    assert len(history) == 1
    assert history[0]["execution_id"] == out["execution"]["execution_id"]
    assert Path(out["execution"]["output_locations"]["rejected"]["csv"]).exists()


def test_validate_dbc_file_rejects_corrupted_or_wrong_extension(tmp_path: Path) -> None:
    wrong_ext = tmp_path / "not_a_dbc.csv"
    wrong_ext.write_text("a,b\n1,2\n", encoding="utf-8")
    res1 = validate_dbc_file(wrong_ext, verify_decompress=False)
    assert res1.valid is False

    corrupted = tmp_path / "broken.dbc"
    corrupted.write_bytes(b"NOT_A_REAL_DBC_FILE")
    res2 = validate_dbc_file(corrupted, verify_decompress=True)
    assert res2.valid is False


def test_mode3_requires_explicit_confirmation_even_when_yaml_unlocked(tmp_path: Path) -> None:
    cfg_file = tmp_path / "project_config.yaml"
    cfg_file.write_text(
        "acquisition:\n  pilot_approved: true\n  full_extraction_enabled: true\n",
        encoding="utf-8",
    )
    with pytest.raises(PermissionError, match="confirmation"):
        run_full_extraction(cfg_file, confirm_authorized=False, confirmation_phrase="")


def test_duplicate_run_detection_and_interrupted_manifest_and_corrupt_jsonl(tmp_path: Path) -> None:
    raw_dir = tmp_path / "raw_sihsus"
    proc_dir = tmp_path / "processed"
    val_dir = tmp_path / "validated"
    logs_dir = tmp_path / "logs"
    raw_dir.mkdir()
    dbc_path = raw_dir / "RDMG2401.dbc"
    dbc_path.write_bytes(b"SYNTHETIC_DBC_DUP")

    cfg_path = tmp_path / "project_config.yaml"
    cfg_path.write_text(
        f"""
acquisition:
  raw_dir: "{raw_dir.as_posix()}"
  processed_dir: "{proc_dir.as_posix()}"
  validated_dir: "{val_dir.as_posix()}"
  logs_dir: "{logs_dir.as_posix()}"
  default_uf: "MG"
scope:
  municipality_ibge_code: "314330"
icd10_target_groups:
  depressive_episodes:
    prefixes: ["F32"]
""",
        encoding="utf-8",
    )

    synthetic_df = pd.DataFrame(
        [
            {
                "MUNIC_RES": "314330",
                "MUNIC_MOV": "314330",
                "DIAG_PRINC": "F322",
                "SEXO": "3",
                "IDADE": "14",
                "DT_INTER": "2024-01-10",
                "DT_SAIDA": "2024-01-12",
                "DIAS_PERM": "2",
                "VAL_TOT": "450.00",
                "IDENT": "1",
            }
        ]
    )

    with patch("acquisition.services.acquisition_service.read_dbc_to_dataframe", return_value=synthetic_df):
        out = run_pilot_extraction(
            dbc_path,
            competency="2024-01",
            mode=MODE_MANUAL,
            config_path=cfg_path,
            verify_decompress=False,
            report_path=tmp_path / "rep.md",
        )
        assert out["execution"]["pipeline_version"] == PIPELINE_VERSION
        assert out["execution"]["source_sha256"]
        assert Path(out["execution"]["manifest_path"]).exists()

        with pytest.raises(RuntimeError, match="Duplicate execution blocked"):
            run_pilot_extraction(
                dbc_path,
                competency="2024-01",
                mode=MODE_MANUAL,
                config_path=cfg_path,
                verify_decompress=False,
                report_path=tmp_path / "rep.md",
                prevent_duplicate=True,
            )

    # Simulate interrupted manifest & corrupt JSONL line resilience
    write_execution_manifest(logs_dir, "exec-crashed-1", {"execution_id": "exec-crashed-1", "status": "RUNNING"})
    assert len(find_interrupted_executions(logs_dir)) == 1
    with (logs_dir / "execution_history.jsonl").open("a", encoding="utf-8") as fh:
        fh.write("{corrupted_json_line\n")
    history = read_execution_history(logs_dir)
    assert len(history) == 1
