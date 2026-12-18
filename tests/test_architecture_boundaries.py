"""AST_BOUNDARY_GUARD tests verifying strict isolation between Layer A (core/) and Layer B (studies/)."""

import ast
from pathlib import Path


def _collect_imports(py_file: Path) -> set[str]:
    tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
    imported: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imported.add(alias.name)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
    return imported


def test_core_layer_never_imports_studies() -> None:
    """Layer A (core/) must stay 100% study-agnostic and never import from studies.*."""
    core_files = list(Path("core").rglob("*.py"))
    assert len(core_files) >= 5
    for py_file in core_files:
        imports = _collect_imports(py_file)
        bad = [mod for mod in imports if mod == "studies" or mod.startswith("studies.")]
        assert not bad, f"AST_BOUNDARY_GUARD violation in {py_file}: core/ imported {bad}"


def test_study_modules_never_cross_import_each_other() -> None:
    """Each isolated study package may import core/ or src/, never another study package."""
    study_dirs = [
        ("study_a_pediatric_mh", "studies.study_a_pediatric_mh"),
        ("study_b_scorpionism", "studies.study_b_scorpionism"),
        ("study_c_covid19", "studies.study_c_covid19"),
    ]
    for folder, own_prefix in study_dirs:
        other_prefixes = [pfx for _, pfx in study_dirs if pfx != own_prefix]
        for py_file in (Path("studies") / folder).rglob("*.py"):
            imports = _collect_imports(py_file)
            for mod in imports:
                assert not any(
                    mod == op or mod.startswith(f"{op}.") for op in other_prefixes
                ), f"Cross-study coupling in {py_file}: imported {mod}"
