"""Axis I — Semantic Chapter V (ICD-10 F00–F99), 4-Band Age Plausibility Matrix, F01 Audit, Co-occurrence & Unit of Analysis."""

from typing import Any, Dict, List, Optional, Tuple
import pandas as pd

from src.epidemiological_analytics import (
    ACTIVE_SECONDARY_COLUMNS,
    ASSOCIATED_DIAG_COLUMNS,
    is_chapter_v_code,
    is_self_harm_code,
    normalize_icd10_code,
    _resolve_numeric_age,
)

CID10_SEMANTIC_VERSION = "1.0.0"

CHAPTER_V_BLOCKS: Tuple[Dict[str, str], ...] = (
    {
        "block": "F00-F09",
        "labelPt": "F00–F09: Transtornos mentais orgânicos, inclusive os sintomáticos",
        "labelEn": "F00–F09: Organic, including symptomatic, mental disorders",
        "cautionPt": "Inclui demências (F00–F03, esperadas em idosos) e delirium/transtornos orgânicos (F05–F09).",
        "cautionEn": "Includes dementias (F00–F03, atypical in youth) and organic/delirium disorders (F05–F09).",
    },
    {
        "block": "F10-F19",
        "labelPt": "F10–F19: Transtornos mentais e comportamentais devidos ao uso de substância psicoativa",
        "labelEn": "F10–F19: Mental and behavioural disorders due to psychoactive substance use",
        "cautionPt": "Em 0–4 anos indica exposição tóxica/perinatal ou erro de codificação.",
        "cautionEn": "In ages 0–4 signals toxic/perinatal exposure or coding error.",
    },
    {
        "block": "F20-F29",
        "labelPt": "F20–F29: Esquizofrenia, transtornos esquizotípicos e transtornos delirantes",
        "labelEn": "F20–F29: Schizophrenia, schizotypal and delusional disorders",
        "cautionPt": "Espectro psicótico raro antes dos 10 anos e altamente improvável abaixo dos 5 anos.",
        "cautionEn": "Psychotic spectrum is rare under age 10 and clinically improbable under age 5.",
    },
    {
        "block": "F30-F39",
        "labelPt": "F30–F39: Transtornos do humor [afetivos]",
        "labelEn": "F30–F39: Mood [affective] disorders",
        "cautionPt": "Predominam em adolescentes (10–17); exige revisão em 5–9 anos e é inconsistente em 0–4 anos.",
        "cautionEn": "Predominates in adolescents (10–17); requires review at 5–9y and is inconsistent at 0–4y.",
    },
    {
        "block": "F40-F48",
        "labelPt": "F40–F48: Transtornos neuróticos, relacionados com o estresse e somatoformes",
        "labelEn": "F40–F48: Neurotic, stress-related and somatoform disorders",
        "cautionPt": "Inclui ansiedade e reações dissociativas/estresse; atípico ou inconsistente em lactentes (<5 anos).",
        "cautionEn": "Includes anxiety and stress/dissociative reactions; atypical/inconsistent under age 5.",
    },
    {
        "block": "F50-F59",
        "labelPt": "F50–F59: Síndromes comportamentais associadas a disfunções fisiológicas e a fatores físicos",
        "labelEn": "F50–F59: Behavioural syndromes associated with physiological disturbances",
        "cautionPt": "Inclui transtornos alimentares e do sono.",
        "cautionEn": "Includes eating and nonorganic sleep disorders.",
    },
    {
        "block": "F60-F69",
        "labelPt": "F60–F69: Transtornos da personalidade e do comportamento do adulto",
        "labelEn": "F60–F69: Disorders of adult personality and behaviour",
        "cautionPt": "Critério CID-10 define padrões adultos; uso em adolescentes (10–17) é atípico e em <10a inconsistente.",
        "cautionEn": "ICD-10 defines adult personality constructs; atypical in ages 10–17 and inconsistent under 10.",
    },
    {
        "block": "F70-F79",
        "labelPt": "F70–F79: Retardo mental / Deficiência intelectual (preservando nomenclatura CID-10 histórica)",
        "labelEn": "F70–F79: Intellectual disability (preserving historical ICD-10 F70–F79 nomenclature)",
        "cautionPt": "Preserva a taxonomia oficial vigente da CID-10 DATASUS mantendo nota terminológica contemporânea.",
        "cautionEn": "Preserves official DATASUS ICD-10 taxonomy while noting contemporary clinical terminology.",
    },
    {
        "block": "F80-F89",
        "labelPt": "F80–F89: Transtornos do desenvolvimento psicológico",
        "labelEn": "F80–F89: Disorders of psychological development",
        "cautionPt": "Inclui TEA (F84) e atrasos do desenvolvimento compatíveis com a infância.",
        "cautionEn": "Includes autism spectrum (F84) and developmental conditions compatible with childhood.",
    },
    {
        "block": "F90-F98",
        "labelPt": "F90–F98: Transtornos comportamentais e emocionais com início habitual na infância e adolescência",
        "labelEn": "F90–F98: Behavioural and emotional disorders with onset usually occurring in childhood and adolescence",
        "cautionPt": "Grupo pediátrico próprio (TDAH, conduta, tiques); compatível em 0–17 anos.",
        "cautionEn": "Pediatric-specific group (hyperkinetic, conduct, tic disorders); compatible across 0–17y.",
    },
    {
        "block": "F99",
        "labelPt": "F99: Transtorno mental não especificado",
        "labelEn": "F99: Mental disorder, not otherwise specified",
        "cautionPt": "Categoria residual de baixa especificidade diagnóstica; requer atenção quando em idade precoce.",
        "cautionEn": "Low-specificity residual category; flags review in early childhood.",
    },
)

FOUR_AGE_BANDS: Tuple[Dict[str, str], ...] = (
    {"key": "0-4", "labelPt": "0–4 anos", "labelEn": "0–4 years"},
    {"key": "5-9", "labelPt": "5–9 anos", "labelEn": "5–9 years"},
    {"key": "10-14", "labelPt": "10–14 anos", "labelEn": "10–14 years"},
    {"key": "15-17", "labelPt": "15–17 anos", "labelEn": "15–17 years"},
)

SEMANTIC_PLAUSIBILITY_RULES: Tuple[Dict[str, str], ...] = (
    {
        "rule_id": "SEM_DEM_001",
        "version": CID10_SEMANTIC_VERSION,
        "level": "INCONSISTENCIA_PROVAVEL",
        "source": "OMS/DATASUS CID-10 (F00–F03) + SIGTAP 0303170131/0303170140",
        "justification_pt": "Demências degenerativas ou vasculares (F00, F01, F02, F03) em população 0–17 anos apresentam inconsistência clínico-epidemiológica provável e exigem auditoria de codificação/faturamento.",
        "justification_en": "Vascular or degenerative dementias (F00–F03) in patients aged 0–17 indicate probable coding/billing inconsistency requiring audit.",
    },
    {
        "rule_id": "SEM_UNDER5_002",
        "version": CID10_SEMANTIC_VERSION,
        "level": "INCONSISTENCIA_PROVAVEL",
        "source": "Protocolo Clínico Pediátrico + Metodologia SIH/SUS v4.1",
        "justification_pt": "Transtornos por substância (F10–F19), psicoses (F20–F29), humor (F30–F39), neuróticos (F40–F48), personalidade adulta (F60–F69) ou X60–X84 registrados em 0–4 anos são clinicamente improváveis (erro de data de nascimento/COD_IDADE ou seleção de CID).",
        "justification_en": "Substance use (F10–F19), psychosis (F20–F29), mood (F30–F39), neurotic (F40–F48), adult personality (F60–F69) or X60–X84 in ages 0–4 indicate probable DOB/COD_IDADE or ICD selection error.",
    },
    {
        "rule_id": "SEM_PERS_CHILD_003",
        "version": CID10_SEMANTIC_VERSION,
        "level": "INCONSISTENCIA_PROVAVEL",
        "source": "CID-10 OMS Diretrizes Diagnósticas F60–F69",
        "justification_pt": "Diagnóstico de transtorno da personalidade do adulto (F60–F69) em menores de 10 anos contraria o critério etário mínimo da CID-10.",
        "justification_en": "Adult personality disorder (F60–F69) coded below age 10 conflicts with ICD-10 diagnostic age criteria.",
    },
    {
        "rule_id": "SEM_PERS_ADOL_004",
        "version": CID10_SEMANTIC_VERSION,
        "level": "ATIPICO",
        "source": "CID-10 OMS F60–F69 (uso cauteloso em 10–17 anos)",
        "justification_pt": "F60–F69 em adolescentes (10–17 anos) pode ocorrer na prática hospitalar, mas é nosologicamente atípico antes dos 18 anos e requer revisão clínica.",
        "justification_en": "F60–F69 in adolescents (10–17y) occurs in hospital records but is nosologically atypical prior to adulthood.",
    },
    {
        "rule_id": "SEM_EARLY_MOOD_SH_005",
        "version": CID10_SEMANTIC_VERSION,
        "level": "ATIPICO",
        "source": "Epidemiologia Psiquiátrica Pediátrica + Auditoria SIH/SUS",
        "justification_pt": "Episódios depressivos/humor (F30–F39), psicoses (F20–F29) ou autolesão (X60–X84) em faixa de 5–9 anos são ocorrências atípicas raras que requerem verificação humana.",
        "justification_en": "Mood (F30–F39), psychotic (F20–F29) or self-harm (X60–X84) codes in ages 5–9 are rare atypical events requiring review.",
    },
    {
        "rule_id": "SEM_F068_ODONTO_006",
        "version": CID10_SEMANTIC_VERSION,
        "level": "ATIPICO",
        "source": "SIGTAP 0414020413 (Tratamento odontológico para pacientes com necessidades especiais)",
        "justification_pt": "Uso recorrente de F068/F069 ou F05–F09 em pediatria frequentemente reflete pareamento administrativo para atendimento odontológico/neurológico ou transtorno orgânico inespecífico.",
        "justification_en": "Pediatric F068/F069 frequently pairs with specialized dental/neurological billing (SIGTAP 0414020413) or non-specific organic encephalopathy.",
    },
    {
        "rule_id": "SEM_COMPAT_000",
        "version": CID10_SEMANTIC_VERSION,
        "level": "COMPATIVEL",
        "source": "OMS/DATASUS CID-10 Capítulo V",
        "justification_pt": "Sem inconsistência clínico-etária relevante identificada na faixa etária registrada.",
        "justification_en": "No relevant age-diagnosis inconsistency detected for the recorded stratum.",
    },
)


def classify_chapter_v_official_block(code: object) -> Optional[str]:
    """Map normalized ICD-10 code to its official 11 Chapter V blocks (F00–F09 .. F99)."""
    norm = normalize_icd10_code(code)
    if len(norm) < 3 or norm[0] != "F" or not norm[1:3].isdigit():
        return None
    num = int(norm[1:3])
    if 0 <= num <= 9:
        return "F00-F09"
    if 10 <= num <= 19:
        return "F10-F19"
    if 20 <= num <= 29:
        return "F20-F29"
    if 30 <= num <= 39:
        return "F30-F39"
    if 40 <= num <= 48:
        return "F40-F48"
    if 50 <= num <= 59:
        return "F50-F59"
    if 60 <= num <= 69:
        return "F60-F69"
    if 70 <= num <= 79:
        return "F70-F79"
    if 80 <= num <= 89:
        return "F80-F89"
    if 90 <= num <= 98:
        return "F90-F98"
    return "F99"


def _four_band_age(row: pd.Series) -> str:
    age_num = _resolve_numeric_age(row)
    if age_num is None and "COD_IDADE" in row and "IDADE" in row:
        cod = str(row.get("COD_IDADE") or "").strip()
        raw_id = pd.to_numeric(row.get("IDADE"), errors="coerce")
        if not pd.isna(raw_id):
            if cod in {"2", "3"}:
                age_num = 0.0
            elif cod == "4":
                age_num = float(raw_id)
            elif cod == "5":
                age_num = 100.0 + float(raw_id)
    if age_num is None or age_num < 0 or age_num > 17:
        return "unclassified"
    if age_num < 5:
        return "0-4"
    if age_num < 10:
        return "5-9"
    if age_num < 15:
        return "10-14"
    return "15-17"


def classify_semantic_plausibility(code: object, age_band: str, proc_rea: str = "") -> Tuple[str, str]:
    """Return (level, rule_id) for the 4-band ICD-10 x age plausibility matrix."""
    norm = normalize_icd10_code(code)
    blk = classify_chapter_v_official_block(norm)

    if is_self_harm_code(norm):
        if age_band == "0-4":
            return "INCONSISTENCIA_PROVAVEL", "SEM_UNDER5_002"
        if age_band == "5-9":
            return "ATIPICO", "SEM_EARLY_MOOD_SH_005"
        return "COMPATIVEL", "SEM_COMPAT_000"

    if blk is None:
        return "COMPATIVEL", "SEM_COMPAT_000"

    if norm[:3] in {"F00", "F01", "F02", "F03"}:
        return "INCONSISTENCIA_PROVAVEL", "SEM_DEM_001"

    if age_band == "0-4":
        if blk in {"F10-F19", "F20-F29", "F30-F39", "F40-F48", "F50-F59", "F60-F69"}:
            return "INCONSISTENCIA_PROVAVEL", "SEM_UNDER5_002"
        if blk == "F00-F09" or norm.startswith(("F06", "F09")):
            return "ATIPICO", "SEM_F068_ODONTO_006"
        return "COMPATIVEL", "SEM_COMPAT_000"

    if age_band == "5-9":
        if blk == "F60-F69":
            return "INCONSISTENCIA_PROVAVEL", "SEM_PERS_CHILD_003"
        if blk in {"F20-F29", "F30-F39", "F10-F19"}:
            return "ATIPICO", "SEM_EARLY_MOOD_SH_005"
        if blk == "F00-F09":
            return "ATIPICO", "SEM_F068_ODONTO_006"
        return "COMPATIVEL", "SEM_COMPAT_000"

    if blk == "F60-F69":
        return "ATIPICO", "SEM_PERS_ADOL_004"

    if norm.startswith(("F068", "F069")) or str(proc_rea).strip() == "0414020413":
        return "ATIPICO", "SEM_F068_ODONTO_006"

    return "COMPATIVEL", "SEM_COMPAT_000"


def _icd_external_or_chapter_label(code: str) -> str:
    if not code:
        return "NONE"
    if is_chapter_v_code(code):
        return classify_chapter_v_official_block(code) or "F_OTHER"
    if is_self_harm_code(code):
        return "X60-X84 (Cap. XX)"
    lead = code[0]
    if lead in {"S", "T"}:
        return "S00-T98 (Trauma/Enven.)"
    if lead in {"V", "W", "X", "Y"}:
        return "V01-Y98 (Outras Causas Ext.)"
    if lead == "Z":
        return "Z00-Z99 (Fatores/Contatos)"
    return f"{lead}00-{lead}99"


def analyze_f01_and_organic_anomalies(df: pd.DataFrame) -> Dict[str, Any]:
    """Forensic audit of F01 (2024 n=9, all years n=17) and F00/F03/F068 patterns without raw row PII."""
    if len(df) == 0 or "DIAG_PRINC" not in df.columns:
        return {
            "f01_total_series": 0,
            "f01_2024_count": 0,
            "f01_by_year": {},
            "f01_codes": {},
            "f01_age_range_years": None,
            "f01_single_cnes_concentration": False,
            "f01_distinct_cnes_count": 0,
            "f01_zero_val_tot_count": 0,
            "f01_all_ident_1": True,
            "f01_seq_aih5_all_zero": True,
            "f01_procedures": {},
            "f01_espec_counts": {},
            "f01_los_mean": None,
            "f01_los_min_max": None,
            "f01_sex_counts": {"male": 0, "female": 0},
            "f01_classification": "INCONSISTENCIA_PROVAVEL",
            "f00_f03_total": 0,
            "f068_total": 0,
            "f068_odonto_0414020413_count": 0,
        }

    work = df.copy()
    work["_DP"] = work["DIAG_PRINC"].apply(normalize_icd10_code)
    work["_CAT3"] = work["_DP"].str.slice(0, 3)
    if "COMPETENCIA" in work.columns:
        work["_YR"] = work["COMPETENCIA"].astype(str).str.slice(0, 4)
    else:
        work["_YR"] = work["DT_INTER"].astype(str).str.slice(0, 4) if "DT_INTER" in work.columns else "unknown"

    f01 = work[work["_CAT3"] == "F01"].copy()
    f01_n = int(len(f01))
    ages = [a for a in f01.apply(_resolve_numeric_age, axis=1).tolist() if a is not None]
    los_s = pd.to_numeric(f01["DIAS_PERM"], errors="coerce").dropna() if "DIAS_PERM" in f01.columns and f01_n > 0 else pd.Series(dtype=float)
    vt_s = pd.to_numeric(f01["VAL_TOT"], errors="coerce").dropna() if "VAL_TOT" in f01.columns and f01_n > 0 else pd.Series(dtype=float)
    cnes_n = int(f01["CNES"].fillna("").astype(str).str.strip().replace("", pd.NA).dropna().nunique()) if "CNES" in f01.columns and f01_n > 0 else 0
    sx_s = f01["SEXO"].fillna("").astype(str).str.strip() if "SEXO" in f01.columns and f01_n > 0 else pd.Series(dtype=str)

    f00_03 = work[work["_CAT3"].isin(["F00", "F03"])]
    f068 = work[work["_DP"] == "F068"]
    odonto_cnt = int((f068["PROC_REA"].fillna("").astype(str).str.strip() == "0414020413").sum()) if "PROC_REA" in f068.columns and len(f068) > 0 else 0

    by_yr = {str(k): int(v) for k, v in f01["_YR"].value_counts().sort_index().items()}
    return {
        "f01_total_series": f01_n,
        "f01_2024_count": by_yr.get("2024", 0),
        "f01_by_year": by_yr,
        "f01_codes": {str(k): int(v) for k, v in f01["_DP"].value_counts().items()},
        "f01_age_range_years": [int(min(ages)), int(max(ages))] if ages else None,
        "f01_single_cnes_concentration": (f01_n > 0 and cnes_n == 1),
        "f01_distinct_cnes_count": cnes_n,
        "f01_zero_val_tot_count": int((vt_s == 0).sum()) if len(vt_s) > 0 else 0,
        "f01_all_ident_1": bool((f01["IDENT"].fillna("").astype(str).str.strip() == "1").all()) if "IDENT" in f01.columns and f01_n > 0 else True,
        "f01_seq_aih5_all_zero": bool((f01["SEQ_AIH5"].fillna("000").astype(str).str.strip().isin(["000", "0", ""])).all()) if "SEQ_AIH5" in f01.columns and f01_n > 0 else True,
        "f01_procedures": {str(k): int(v) for k, v in f01["PROC_REA"].fillna("").astype(str).str.strip().value_counts().items()} if "PROC_REA" in f01.columns and f01_n > 0 else {},
        "f01_espec_counts": {str(k): int(v) for k, v in f01["ESPEC"].fillna("").astype(str).str.strip().value_counts().items()} if "ESPEC" in f01.columns and f01_n > 0 else {},
        "f01_los_mean": round(float(los_s.mean()), 2) if len(los_s) > 0 else None,
        "f01_los_min_max": [int(los_s.min()), int(los_s.max())] if len(los_s) > 0 else None,
        "f01_sex_counts": {"male": int((sx_s == "1").sum()), "female": int((sx_s == "3").sum())},
        "f01_classification": "INCONSISTENCIA_PROVAVEL",
        "f00_f03_total": int(len(f00_03)),
        "f068_total": int(len(f068)),
        "f068_odonto_0414020413_count": odonto_cnt,
    }


def analyze_unit_of_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """Differentiate AIH billing records, initial/continuation IDENT, admissions, diagnoses & patients."""
    total_aihs = int(len(df))
    unique_n_aih = int(df["N_AIH"].astype("string").str.strip().replace("", pd.NA).dropna().nunique()) if "N_AIH" in df.columns and total_aihs > 0 else total_aihs
    ident_s = df["IDENT"].fillna("1").astype(str).str.strip() if "IDENT" in df.columns and total_aihs > 0 else pd.Series(dtype=str)
    seq_s = df["SEQ_AIH5"].fillna("000").astype(str).str.strip() if "SEQ_AIH5" in df.columns and total_aihs > 0 else pd.Series(dtype=str)
    dp_s = df["DIAG_PRINC"].apply(normalize_icd10_code) if "DIAG_PRINC" in df.columns and total_aihs > 0 else pd.Series(dtype=str)

    sec_cols = [c for c in ACTIVE_SECONDARY_COLUMNS if c in df.columns]
    sec_filled = 0
    for sc in sec_cols:
        sec_filled += int(df[sc].apply(normalize_icd10_code).ne("").sum())

    return {
        "total_aih_records": total_aihs,
        "unique_n_aih_records": unique_n_aih,
        "initial_aih_ident_1": int((ident_s == "1").sum()) if total_aihs > 0 else 0,
        "continuation_aih_ident_5": int((ident_s == "5").sum()) if total_aihs > 0 else 0,
        "other_ident": int((~ident_s.isin(["1", "5"])).sum()) if total_aihs > 0 else 0,
        "seq_aih5_nonzero": int((~seq_s.isin(["000", "0", ""])).sum()) if total_aihs > 0 else 0,
        "principal_diagnoses_count": int(dp_s.ne("").sum()) if total_aihs > 0 else 0,
        "secondary_diagnoses_positions_filled": sec_filled,
        "unique_patients_identifiable": False,
        "individual_readmission_rate_computable": False,
        "notePt": "Cada linha representa uma AIH faturada (unidade administrativa), nunca um indivíduo único; ausência de chave longitudinal de paciente impede cálculo de reinternação.",
        "noteEn": "Each row represents a billed AIH authorization (administrative unit), never a unique patient; lack of longitudinal patient key prevents readmission rate calculation.",
    }


def analyze_diagnostic_cooccurrence(df: pd.DataFrame) -> Dict[str, Any]:
    """Analyze principal F00–F99 block vs secondary DIAGSEC1..9 categories while keeping X60–X84 separate."""
    if len(df) == 0 or "DIAG_PRINC" not in df.columns:
        return {"cap_v_with_any_secondary": 0, "cap_v_secondary_pairs": [], "non_cap_v_with_x60_x84": 0}

    dp_s = df["DIAG_PRINC"].apply(normalize_icd10_code)
    sec_cols = [c for c in ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS if c in df.columns]

    capv_with_sec = 0
    pairs: Dict[Tuple[str, str], int] = {}
    non_capv_x = 0

    for idx, row in df.iterrows():
        dp_code = dp_s.loc[idx]
        blk = classify_chapter_v_official_block(dp_code)
        sec_codes = [normalize_icd10_code(row.get(sc)) for sc in sec_cols]
        sec_codes = [c for c in sec_codes if c]
        if blk is not None:
            if sec_codes:
                capv_with_sec += 1
                for sc in sec_codes:
                    grp = _icd_external_or_chapter_label(sc)
                    pairs[(blk, grp)] = pairs.get((blk, grp), 0) + 1
        else:
            if is_self_harm_code(dp_code) or any(is_self_harm_code(sc) for sc in sec_codes):
                non_capv_x += 1

    pair_rows = [
        {"principalBlock": k[0], "secondaryGroup": k[1], "count": v}
        for k, v in sorted(pairs.items(), key=lambda x: (-x[1], x[0]))
    ]
    return {
        "cap_v_with_any_secondary": capv_with_sec,
        "cap_v_secondary_pairs": pair_rows,
        "non_cap_v_with_x60_x84": non_capv_x,
    }


def compute_cid10_semantic_analysis(df: pd.DataFrame) -> Dict[str, Any]:
    """Compute complete Axis I semantic inventory, 4-band plausibility matrix, F01 audit, co-occurrence & units."""
    if len(df) == 0 or "DIAG_PRINC" not in df.columns:
        return {
            "semantic_version": CID10_SEMANTIC_VERSION,
            "chapter_v_total": 0,
            "invalid_f_codes": {},
            "blocks_summary": [],
            "plausibility_levels_summary": {"COMPATIVEL": 0, "ATIPICO": 0, "INCONSISTENCIA_PROVAVEL": 0},
            "plausibility_by_block": [],
            "f01_audit": analyze_f01_and_organic_anomalies(df),
            "cooccurrence": analyze_diagnostic_cooccurrence(df),
            "unit_of_analysis": analyze_unit_of_analysis(df),
            "rules_catalog": list(SEMANTIC_PLAUSIBILITY_RULES),
        }

    work = df.copy()
    work["_DP"] = work["DIAG_PRINC"].apply(normalize_icd10_code)
    f_all = work[work["_DP"].str.startswith("F")].copy()
    valid_f_mask = f_all["_DP"].str.match(r"^F[0-9]{2}[0-9A-Z]?$")
    invalid_f = f_all.loc[~valid_f_mask, "_DP"].value_counts().to_dict()

    capv = f_all.loc[valid_f_mask].copy()
    capv["_BLK"] = capv["_DP"].apply(classify_chapter_v_official_block)
    capv["_BAND"] = capv.apply(_four_band_age, axis=1)
    capv_n = int(len(capv))

    levels_tot = {"COMPATIVEL": 0, "ATIPICO": 0, "INCONSISTENCIA_PROVAVEL": 0}
    block_age_lvl: Dict[str, Dict[str, Any]] = {}
    for b_meta in CHAPTER_V_BLOCKS:
        b_id = b_meta["block"]
        block_age_lvl[b_id] = {
            **b_meta,
            "total": 0,
            "pctOfChapterV": 0.0,
            "ages": {ab["key"]: 0 for ab in FOUR_AGE_BANDS},
            "levels": {"COMPATIVEL": 0, "ATIPICO": 0, "INCONSISTENCIA_PROVAVEL": 0},
        }

    for _, row in capv.iterrows():
        b_id = row["_BLK"]
        band = row["_BAND"]
        proc = str(row.get("PROC_REA") or "").strip()
        lvl, _ = classify_semantic_plausibility(row["_DP"], band, proc_rea=proc)
        levels_tot[lvl] += 1
        entry = block_age_lvl[b_id]
        entry["total"] += 1
        if band in entry["ages"]:
            entry["ages"][band] += 1
        entry["levels"][lvl] += 1

    blocks_summary: List[Dict[str, Any]] = []
    plaus_by_block: List[Dict[str, Any]] = []
    for b_meta in CHAPTER_V_BLOCKS:
        e = block_age_lvl[b_meta["block"]]
        e["pctOfChapterV"] = round((e["total"] / capv_n) * 100.0, 2) if capv_n else 0.0
        blocks_summary.append(e)
        plaus_by_block.append(
            {
                "block": b_meta["block"],
                "total": e["total"],
                "COMPATIVEL": e["levels"]["COMPATIVEL"],
                "ATIPICO": e["levels"]["ATIPICO"],
                "INCONSISTENCIA_PROVAVEL": e["levels"]["INCONSISTENCIA_PROVAVEL"],
            }
        )

    # Also inspect X60-X84 across semantic 4-band plausibility
    sec_cols = [c for c in ACTIVE_SECONDARY_COLUMNS + ASSOCIATED_DIAG_COLUMNS if c in work.columns]
    x_levels = {"COMPATIVEL": 0, "ATIPICO": 0, "INCONSISTENCIA_PROVAVEL": 0}
    for idx, row in work.iterrows():
        codes = [work["_DP"].loc[idx]] + [normalize_icd10_code(row.get(c)) for c in sec_cols]
        x_codes = [c for c in codes if is_self_harm_code(c)]
        if x_codes:
            band = _four_band_age(row)
            lvl, _ = classify_semantic_plausibility(x_codes[0], band)
            x_levels[lvl] += 1

    return {
        "semantic_version": CID10_SEMANTIC_VERSION,
        "chapter_v_total": capv_n,
        "invalid_f_codes": {str(k): int(v) for k, v in invalid_f.items()},
        "blocks_summary": blocks_summary,
        "plausibility_levels_summary": levels_tot,
        "x60_x84_plausibility_summary": x_levels,
        "plausibility_by_block": plaus_by_block,
        "f01_audit": analyze_f01_and_organic_anomalies(df),
        "cooccurrence": analyze_diagnostic_cooccurrence(df),
        "unit_of_analysis": analyze_unit_of_analysis(df),
        "rules_catalog": list(SEMANTIC_PLAUSIBILITY_RULES),
    }
