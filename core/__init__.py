"""Layer A: Neutral, study-agnostic data ingestion, pediatric envelope barrier, DuckDB OLAP & Menu Especial gate."""

from core.contracts import (
    PEDIATRIC_AGE_MAX,
    PEDIATRIC_AGE_MIN,
    VALID_STUDY_PATHS,
    BronzeIngestionReceipt,
    GateDecisionReceipt,
    StudyProtocolSpec,
    enforce_pediatric_envelope,
    validate_bronze_schema,
    validate_pediatric_study_frame,
)
from core.dbc_adapter import compute_sha256, inspect_dbc_counts, read_dbc_to_dataframe, validate_dbc_file
from core.duckdb_engine import query_parquet, summarize_bronze_parquet

__all__ = [
    "PEDIATRIC_AGE_MAX",
    "PEDIATRIC_AGE_MIN",
    "VALID_STUDY_PATHS",
    "BronzeIngestionReceipt",
    "GateDecisionReceipt",
    "StudyProtocolSpec",
    "compute_sha256",
    "enforce_pediatric_envelope",
    "inspect_dbc_counts",
    "query_parquet",
    "read_dbc_to_dataframe",
    "summarize_bronze_parquet",
    "validate_bronze_schema",
    "validate_dbc_file",
    "validate_pediatric_study_frame",
]
