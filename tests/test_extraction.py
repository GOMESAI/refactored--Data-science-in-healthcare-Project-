"""Tests for DBC/CSV extraction and CSV/Parquet export utilities."""

from pathlib import Path

import pandas as pd
import pytest

from src.extract_pilot import export_dataframe, inspect_pilot_file, read_dbc_to_dataframe


def test_read_dbc_rejects_missing_or_wrong_extension(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        read_dbc_to_dataframe(tmp_path / "missing.dbc")

    csv_file = tmp_path / "sample.csv"
    csv_file.write_text("MUNIC_RES,IDADE\n314330,12\n", encoding="utf-8")
    with pytest.raises(ValueError):
        read_dbc_to_dataframe(csv_file)


def test_export_dataframe_writes_csv_and_parquet(tmp_path: Path) -> None:
    df = pd.DataFrame([{"MUNIC_RES": "314330", "IDADE": "14", "IDENT": "1"}])
    outputs = export_dataframe(df, tmp_path, "pilot_sample", formats=("csv", "parquet"))
    assert Path(outputs["csv"]).exists()
    assert Path(outputs["parquet"]).exists()

    loaded = pd.read_parquet(outputs["parquet"])
    assert len(loaded) == 1
    assert str(loaded.iloc[0]["MUNIC_RES"]) == "314330"


def test_inspect_pilot_csv_reports_missing_fields(tmp_path: Path) -> None:
    csv_file = tmp_path / "mini.csv"
    csv_file.write_text("MUNIC_RES,IDADE\n314330,10\n", encoding="utf-8")
    report = inspect_pilot_file(csv_file, ["MUNIC_RES", "IDADE", "IDENT"])
    assert report["rows"] == 1
    assert report["missing_expected_fields"] == ["IDENT"]
