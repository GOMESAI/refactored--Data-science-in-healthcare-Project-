"""Pilot extraction and DBC/CSV reader for SIH/SUS files (Pre-Extraction & Week 1).

Uses `pyreaddbc.dbc2dbf` + `dbfread.DBF` inside a temporary directory so original
`.dbc` files are always preserved untouched.

Usage:
    python -m src.extract_pilot --input data/raw/sihsus/RDMG2401.dbc
"""

import argparse
import shutil
import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Dict, Iterable, Iterator, List

import pandas as pd
import yaml
from dbfread import DBF
from pyreaddbc import dbc2dbf

from src.quality_checks import check_required_columns


@contextmanager
def decompressed_dbf(dbc_path: Path) -> Iterator[Path]:
    """Decompress a .dbc file into an ASCII-safe temporary .dbf, preserving the original."""
    src_path = Path(dbc_path)
    if not src_path.exists():
        raise FileNotFoundError(f"DBC file not found: {src_path}")
    if src_path.suffix.lower() != ".dbc":
        raise ValueError(f"Expected a .dbc file, got: {src_path.name}")

    with tempfile.TemporaryDirectory(prefix="sih_") as tmpdir:
        tmp_dbc = Path(tmpdir) / "source.dbc"
        tmp_dbf = Path(tmpdir) / "output.dbf"
        # Copy to an ASCII temp filename so pyreaddbc's C fopen() handles Windows Unicode paths cleanly.
        shutil.copy2(src_path, tmp_dbc)
        dbc2dbf(str(tmp_dbc), str(tmp_dbf))
        if not tmp_dbf.exists() or tmp_dbf.stat().st_size == 0:
            raise ValueError(f"DBC decompression produced an empty DBF for: {src_path.name}")
        yield tmp_dbf


def load_config(config_path: Path) -> Dict:
    """Load YAML project configuration."""
    with config_path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def read_dbc_to_dataframe(dbc_path: Path, encoding: str = "iso-8859-1") -> pd.DataFrame:
    """Decompress a DATASUS .dbc file into a temporary .dbf and load as a DataFrame."""
    with decompressed_dbf(Path(dbc_path)) as tmp_dbf:
        table = DBF(str(tmp_dbf), encoding=encoding, load=True, char_decode_errors="replace")
        records = list(table)
        if not records:
            return pd.DataFrame(columns=list(table.field_names))
        df = pd.DataFrame(records)
        for col in df.columns:
            df[col] = df[col].where(df[col].notna(), None)
        return df


def read_source_dataframe(input_path: Path, encoding: str = "iso-8859-1") -> pd.DataFrame:
    """Read either a .dbc or .csv SIH/SUS file into a DataFrame."""
    path = Path(input_path)
    suffix = path.suffix.lower()
    if suffix == ".dbc":
        return read_dbc_to_dataframe(path, encoding=encoding)
    if suffix == ".csv":
        return pd.read_csv(path, dtype=str, low_memory=False)
    raise ValueError(f"Unsupported source extension '{path.suffix}'. Expected .dbc or .csv.")


def export_dataframe(
    df: pd.DataFrame,
    output_dir: Path,
    base_name: str,
    formats: Iterable[str] = ("csv", "parquet"),
) -> Dict[str, str]:
    """Export a DataFrame to CSV and/or Parquet inside output_dir."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    outputs: Dict[str, str] = {}
    fmt_set = {f.lower().strip() for f in formats}

    if "csv" in fmt_set:
        csv_path = out_dir / f"{base_name}.csv"
        df.to_csv(csv_path, index=False, encoding="utf-8")
        outputs["csv"] = str(csv_path)

    if "parquet" in fmt_set:
        pq_path = out_dir / f"{base_name}.parquet"
        df_pq = df.copy()
        for col in df_pq.columns:
            if df_pq[col].dtype == object:
                df_pq[col] = df_pq[col].astype("string")
        df_pq.to_parquet(pq_path, index=False)
        outputs["parquet"] = str(pq_path)

    return outputs


def inspect_pilot_file(input_path: Path, expected_fields: List[str]) -> Dict[str, object]:
    """Inspect a pilot .dbc or .csv file for row count, columns, and missing expected fields."""
    df = read_source_dataframe(Path(input_path))
    missing = check_required_columns(df, expected_fields)
    return {
        "file": str(input_path),
        "rows": int(len(df)),
        "columns_found": list(df.columns),
        "missing_expected_fields": missing,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a pilot SIH/SUS .dbc or .csv file.")
    parser.add_argument("--input", required=True, help="Path to pilot .dbc or .csv file")
    parser.add_argument("--config", default="config/project_config.yaml", help="Path to YAML config")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    report = inspect_pilot_file(Path(args.input), cfg["expected_sih_fields"])
    for key, value in report.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
