"""Isolated study registry connecting specs and runners for CLI, Streamlit, and Menu Especial."""

from typing import Dict, Tuple

from core.contracts import StudyProtocolSpec
from core.protocol_gate import StudyRunner
from studies.study_a_pediatric_mh.protocol import SPEC_STUDY_A, run_study_a
from studies.study_b_scorpionism.protocol import SPEC_STUDY_B, run_study_b
from studies.study_c_covid19.protocol import SPEC_STUDY_C, run_study_c

STUDY_REGISTRY: Dict[str, Tuple[StudyProtocolSpec, StudyRunner]] = {
    SPEC_STUDY_A.study_id: (SPEC_STUDY_A, run_study_a),
    SPEC_STUDY_B.study_id: (SPEC_STUDY_B, run_study_b),
    SPEC_STUDY_C.study_id: (SPEC_STUDY_C, run_study_c),
}


def get_study_spec(study_id: str) -> StudyProtocolSpec:
    if study_id not in STUDY_REGISTRY:
        raise ValueError(f"Unknown study_id '{study_id}'. Available: {list(STUDY_REGISTRY)}")
    return STUDY_REGISTRY[study_id][0]


def get_study_runner(study_id: str) -> StudyRunner:
    if study_id not in STUDY_REGISTRY:
        raise ValueError(f"Unknown study_id '{study_id}'. Available: {list(STUDY_REGISTRY)}")
    return STUDY_REGISTRY[study_id][1]
