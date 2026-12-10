"""File integrity and duplicate verification utilities for SIH/SUS DBC files."""

import hashlib
import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Dict, Optional

from src.extract_pilot import decompressed_dbf


@dataclass
class IntegrityResult:
    """Result of validating a candidate .dbc file."""

    valid: bool
    file_path: str
    size_bytes: int
    sha256: str
    error: Optional[str] = None

    def to_dict(self) -> Dict[str, object]:
        return asdict(self)


def compute_sha256(file_path: Path, chunk_size: int = 1024 * 1024) -> str:
    """Compute SHA-256 hex digest of a local file."""
    digest = hashlib.sha256()
    with Path(file_path).open("rb") as fh:
        while True:
            chunk = fh.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def validate_dbc_file(file_path: Path, verify_decompress: bool = True) -> IntegrityResult:
    """Verify extension, non-empty size, and optionally real DBC decompression."""
    path = Path(file_path)
    if not path.exists() or not path.is_file():
        return IntegrityResult(False, str(path), 0, "", f"File not found: {path}")
    if path.suffix.lower() != ".dbc":
        return IntegrityResult(False, str(path), path.stat().st_size, "", f"Invalid extension '{path.suffix}': expected .dbc")

    size_bytes = path.stat().st_size
    if size_bytes == 0:
        return IntegrityResult(False, str(path), 0, "", "DBC file is empty (0 bytes).")

    sha256 = compute_sha256(path)
    if verify_decompress:
        try:
            with decompressed_dbf(path):
                pass
        except Exception as exc:
            return IntegrityResult(False, str(path), size_bytes, sha256, f"DBC decompression failed: {exc}")

    return IntegrityResult(True, str(path), size_bytes, sha256, None)


def find_duplicate_by_hash(raw_dir: Path, sha256: str) -> Optional[Path]:
    """Return existing file path in raw_dir matching sha256, or None if unique."""
    target = Path(raw_dir)
    if not target.exists():
        return None

    for meta_file in sorted(target.glob("*.meta.json")):
        try:
            data = json.loads(meta_file.read_text(encoding="utf-8"))
            if data.get("sha256") == sha256:
                imported = Path(data.get("imported_path", ""))
                if imported.exists():
                    return imported
        except (OSError, json.JSONDecodeError):
            continue

    for dbc_file in sorted(target.glob("*.dbc")):
        if compute_sha256(dbc_file) == sha256:
            return dbc_file
    return None
