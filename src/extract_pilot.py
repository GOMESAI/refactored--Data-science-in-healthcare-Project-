"""Pilot extraction inspector for SIH/SUS files (Pre-Extraction & Week 1).

Usage:
    python -m src.extract_pilot --input data/raw/piloto_sih.csv
"""

import argparse
from pathlib import Path
from typing import Dict

import pandas as pd
import yaml

from src.quality_checks import check_required_columns


def load_config(config_path: Path) -> Dict:
    """Load YAML project configuration."""
    with config_path.open("r", encoding="utf-8") as fh:
        return yaml.safe_load(fh)


def inspect_pilot_file(input_path: Path, expected_fields: list[str]) -> Dict[str, object]:
    """Inspect a pilot CSV file for row count, columns, and missing expected SIH/SUS fields."""
    df = pd.read_csv(input_path, dtype=str, low_memory=False)
    missing = check_required_columns(df, expected_fields)
    return {
        "file": str(input_path),
        "rows": int(len(df)),
        "columns_found": list(df.columns),
        "missing_expected_fields": missing,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a pilot SIH/SUS CSV file.")
    parser.add_argument("--input", required=True, help="Path to pilot CSV inside data/raw/")
    parser.add_argument("--config", default="config/project_config.yaml", help="Path to YAML config")
    args = parser.parse_args()

    cfg = load_config(Path(args.config))
    report = inspect_pilot_file(Path(args.input), cfg["expected_sih_fields"])
    for key, value in report.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
