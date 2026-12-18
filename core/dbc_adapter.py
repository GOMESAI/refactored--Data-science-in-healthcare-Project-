"""Neutral DBC adapter wrapping verified decompression and SHA-256 checks without study-specific rules."""

from pathlib import Path
from typing import Any, Dict

import pandas as pd

from acquisition.services.integrity_checker import compute_sha256, validate_dbc_file
from src.extract_pilot import decompressed_dbf, read_dbc_to_dataframe


def inspect_dbc_counts(dbc_path: Path | str) -> Dict[str, Any]:
    """Stream DBF header/record count from a compressed .dbc without materializing all tables."""
    target = Path(dbc_path)
    integrity = validate_dbc_file(target, verify_decompress=True)
    if not integrity.valid:
        raise ValueError(integrity.error or f"Invalid DBC file: {target}")

    from dbfread import DBF

    with decompressed_dbf(target) as dbf_path:
        table = DBF(str(dbf_path), encoding="latin1", load=False)
        record_count = len(table)
        field_names = list(table.field_names)

    return {
        "file": target.as_posix(),
        "sha256": integrity.sha256,
        "size_bytes": integrity.size_bytes,
        "record_count": int(record_count),
        "column_count": len(field_names),
    }


def read_dbc_neutral(dbc_path: Path | str) -> pd.DataFrame:
    """Read compressed DATASUS SIH/SUS .dbc into a clean string-safe DataFrame."""
    return read_dbc_to_dataframe(Path(dbc_path))
