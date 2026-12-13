"""12-Month Annual SIH/SUS Cohort Aggregation & Epidemiological Highlights Engine.

Aggregates validated monthly competencies (Jan–Dec of a configured reference year)
strictly from verified Extraction Harness artifacts without fabricating missing months
or inflating unique N_AIH counts across months.
"""

from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

import pandas as pd

from acquisition.services.file_manager import read_execution_history
from src.epidemiological_analytics import (
    AGE_STRATA_ORDER,
    CHAPTER_V_SUBGROUPS,
    classify_chapter_v_subgroup,
    compute_epidemiological_expansion,
    is_chapter_v_code,
    is_self_harm_code,
    normalize_icd10_code,
)

ANNUAL_ANALYTICS_VERSION = "1.0.0"

MONTH_NAMES: List[Tuple[int, str, str, str, str]] = [
    (1, "Jan", "January", "Jan", "Janeiro"),
    (2, "Feb", "February", "Fev", "Fevereiro"),
    (3, "Mar", "March", "Mar", "Março"),
    (4, "Apr", "April", "Abr", "Abril"),
    (5, "May", "May", "Mai", "Maio"),
    (6, "Jun", "June", "Jun", "Junho"),
    (7, "Jul", "July", "Jul", "Julho"),
    (8, "Aug", "August", "Ago", "Agosto"),
    (9, "Sep", "September", "Set", "Setembro"),
    (10, "Oct", "October", "Out", "Outubro"),
    (11, "Nov", "November", "Nov", "Novembro"),
    (12, "Dec", "December", "Dez", "Dezembro"),
]

# Bilingual WHO/DATASUS ICD-10 Chapter V official 3-char & common subcode titles.
ICD10_CHAPTER_V_CATALOG: Dict[str, Tuple[str, str]] = {
    "F00": ("Dementia in Alzheimer disease", "Demência na doença de Alzheimer"),
    "F01": ("Vascular dementia", "Demência vascular"),
    "F03": ("Unspecified dementia", "Demência não especificada"),
    "F04": ("Organic amnesic syndrome", "Síndrome amnésica orgânica"),
    "F05": ("Delirium, not induced by alcohol/psychoactive substances", "Delirium não induzido pelo álcool/substâncias"),
    "F06": ("Other mental disorders due to brain damage/dysfunction", "Outros transtornos mentais devidos a lesão cerebral"),
    "F07": ("Personality/behavioural disorders due to brain disease", "Transtornos de personalidade/comportamento orgânicos"),
    "F09": ("Unspecified organic mental disorder", "Transtorno mental orgânico não especificado"),
    "F10": ("Mental and behavioural disorders due to use of alcohol", "Transtornos mentais/comportamentais devidos ao álcool"),
    "F11": ("Disorders due to use of opioids", "Transtornos devidos ao uso de opiáceos"),
    "F12": ("Disorders due to use of cannabinoids", "Transtornos devidos ao uso de canabinoides"),
    "F13": ("Disorders due to use of sedatives or hypnotics", "Transtornos devidos a sedativos ou hipnóticos"),
    "F14": ("Disorders due to use of cocaine", "Transtornos devidos ao uso da cocaína"),
    "F15": ("Disorders due to other stimulants", "Transtornos devidos a outros estimulantes"),
    "F16": ("Disorders due to use of hallucinogens", "Transtornos devidos ao uso de alucinógenos"),
    "F17": ("Disorders due to use of tobacco", "Transtornos devidos ao uso de fumo"),
    "F18": ("Disorders due to volatile solvents", "Transtornos devidos a solventes voláteis"),
    "F19": ("Disorders due to multiple drug/psychoactive substance use", "Transtornos devidos a múltiplas drogas/substâncias"),
    "F20": ("Schizophrenia", "Esquizofrenia"),
    "F21": ("Schizotypal disorder", "Transtorno esquizotípico"),
    "F22": ("Persistent delusional disorders", "Transtornos delirantes persistentes"),
    "F23": ("Acute and transient psychotic disorders", "Transtornos psicóticos agudos e transitórios"),
    "F24": ("Induced delusional disorder", "Transtorno delirante induzido"),
    "F25": ("Schizoaffective disorders", "Transtornos esquizoafetivos"),
    "F28": ("Other nonorganic psychotic disorders", "Outros transtornos psicóticos não orgânicos"),
    "F29": ("Unspecified nonorganic psychosis", "Psicose não orgânica não especificada"),
    "F30": ("Manic episode", "Episódio maníaco"),
    "F31": ("Bipolar affective disorder", "Transtorno afetivo bipolar"),
    "F32": ("Depressive episode", "Episódio depressivo"),
    "F320": ("Mild depressive episode", "Episódio depressivo leve"),
    "F321": ("Moderate depressive episode", "Episódio depressivo moderado"),
    "F322": ("Severe depressive episode without psychotic symptoms", "Episódio depressivo grave sem sintomas psicóticos"),
    "F323": ("Severe depressive episode with psychotic symptoms", "Episódio depressivo grave com sintomas psicóticos"),
    "F328": ("Other depressive episodes", "Outros episódios depressivos"),
    "F329": ("Depressive episode, unspecified", "Episódio depressivo não especificado"),
    "F33": ("Recurrent depressive disorder", "Transtorno depressivo recorrente"),
    "F332": ("Recurrent depressive disorder, current episode severe", "Transtorno depressivo recorrente, episódio grave"),
    "F339": ("Recurrent depressive disorder, unspecified", "Transtorno depressivo recorrente não especificado"),
    "F34": ("Persistent mood [affective] disorders", "Transtornos de humor [afetivos] persistentes"),
    "F38": ("Other mood [affective] disorders", "Outros transtornos do humor [afetivos]"),
    "F39": ("Unspecified mood [affective] disorder", "Transtorno do humor [afetivo] não especificado"),
    "F40": ("Phobic anxiety disorders", "Transtornos fóbico-ansiosos"),
    "F41": ("Other anxiety disorders", "Outros transtornos ansiosos"),
    "F410": ("Panic disorder [episodic paroxysmal anxiety]", "Transtorno de pânico"),
    "F411": ("Generalized anxiety disorder", "Ansiedade generalizada"),
    "F412": ("Mixed anxiety and depressive disorder", "Transtorno misto ansioso e depressivo"),
    "F419": ("Anxiety disorder, unspecified", "Transtorno ansioso não especificado"),
    "F42": ("Obsessive-compulsive disorder", "Transtorno obsessivo-compulsivo"),
    "F43": ("Reaction to severe stress, and adjustment disorders", "Reações ao stress grave e transtornos de adaptação"),
    "F44": ("Dissociative [conversion] disorders", "Transtornos dissociativos [de conversão]"),
    "F45": ("Somatoform disorders", "Transtornos somatoformes"),
    "F48": ("Other neurotic disorders", "Outros transtornos neuróticos"),
    "F50": ("Eating disorders", "Transtornos da alimentação"),
    "F51": ("Nonorganic sleep disorders", "Transtornos não orgânicos do sono"),
    "F53": ("Mental disorders associated with the puerperium", "Transtornos mentais associados ao puerpério"),
    "F60": ("Specific personality disorders", "Transtornos específicos da personalidade"),
    "F63": ("Habit and impulse disorders", "Transtornos dos hábitos e dos impulsos"),
    "F70": ("Mild mental retardation", "Retardo mental leve"),
    "F71": ("Moderate mental retardation", "Retardo mental moderado"),
    "F72": ("Severe mental retardation", "Retardo mental grave"),
    "F78": ("Other mental retardation", "Outro retardo mental"),
    "F79": ("Unspecified mental retardation", "Retardo mental não especificado"),
    "F80": ("Specific developmental disorders of speech/language", "Transtornos específicos da fala e linguagem"),
    "F84": ("Pervasive developmental disorders", "Transtornos globais do desenvolvimento"),
    "F840": ("Childhood autism", "Autismo infantil"),
    "F89": ("Unspecified disorder of psychological development", "Transtorno do desenvolvimento psicológico NE"),
    "F90": ("Hyperkinetic disorders", "Transtornos hipercinéticos"),
    "F91": ("Conduct disorders", "Distúrbios de conduta"),
    "F92": ("Mixed disorders of conduct and emotions", "Transtornos mistos de conduta e das emoções"),
    "F93": ("Emotional disorders with onset specific to childhood", "Transtornos emocionais com início na infância"),
    "F94": ("Disorders of social functioning with onset specific to childhood", "Transtornos do funcionamento social na infância"),
    "F95": ("Tic disorders", "Tiques"),
    "F98": ("Other behavioural/emotional disorders with onset in childhood", "Outros transtornos comportamentais/emocionais da infância"),
    "F99": ("Mental disorder, not otherwise specified", "Transtorno mental sem outra especificação"),
}


def describe_icd10_code(code: str) -> Tuple[str, str]:
    """Return bilingual clinical category description for an ICD-10 code."""
    clean = normalize_icd10_code(code)
    if clean in ICD10_CHAPTER_V_CATALOG:
        return ICD10_CHAPTER_V_CATALOG[clean]
    prefix3 = clean[:3]
    if prefix3 in ICD10_CHAPTER_V_CATALOG:
        return ICD10_CHAPTER_V_CATALOG[prefix3]
    return (f"ICD-10 {clean}", f"CID-10 {clean}")


def _rank_chapter_v_codes(df_capv: pd.DataFrame) -> Dict[str, Any]:
    """Compute exact 3-character category and specific DIAG_PRINC rankings for Chapter V rows."""
    total = int(len(df_capv))
    if total == 0:
        return {
            "total_aihs": 0,
            "categories_3char": [],
            "specific_codes": [],
            "top_category": None,
            "top_code": None,
        }

    codes = df_capv["DIAG_PRINC"].map(normalize_icd10_code)
    work = pd.DataFrame({"code": codes, "cat3": codes.str[:3]})

    cat_counts = work["cat3"].value_counts()
    categories_3char: List[Dict[str, Any]] = []
    for cat3, cnt in cat_counts.items():
        desc_en, desc_pt = describe_icd10_code(str(cat3))
        subgroup = classify_chapter_v_subgroup(str(cat3)) or "mental_behavioral_disorders"
        categories_3char.append(
            {
                "code": str(cat3),
                "descEn": desc_en,
                "descPt": desc_pt,
                "subgroupKey": subgroup,
                "count": int(cnt),
                "pct": round(float(cnt) * 100.0 / total, 1),
            }
        )

    code_counts = work["code"].value_counts()
    specific_codes: List[Dict[str, Any]] = []
    for full_code, cnt in code_counts.items():
        desc_en, desc_pt = describe_icd10_code(str(full_code))
        subgroup = classify_chapter_v_subgroup(str(full_code)) or "mental_behavioral_disorders"
        specific_codes.append(
            {
                "code": str(full_code),
                "cat3": str(full_code)[:3],
                "descEn": desc_en,
                "descPt": desc_pt,
                "subgroupKey": subgroup,
                "count": int(cnt),
                "pct": round(float(cnt) * 100.0 / total, 1),
            }
        )

    top_cat_max = categories_3char[0]["count"]
    top_cat_ties = [c["code"] for c in categories_3char if c["count"] == top_cat_max]
    top_code_max = specific_codes[0]["count"]
    top_code_ties = [c["code"] for c in specific_codes if c["count"] == top_code_max]

    return {
        "total_aihs": total,
        "categories_3char": categories_3char,
        "specific_codes": specific_codes,
        "top_category": {**categories_3char[0], "tied_codes": top_cat_ties},
        "top_code": {**specific_codes[0], "tied_codes": top_code_ties},
    }


def _select_dominant_age_stratum(counts_by_age: Dict[str, int]) -> Dict[str, Any]:
    """Identify the age stratum with maximum AIHs (reporting ties transparently)."""
    total = sum(counts_by_age.values())
    if total == 0:
        return {
            "ageEn": None,
            "agePt": None,
            "count": 0,
            "pct": 0.0,
            "tied_strata": [],
        }
    max_cnt = max(counts_by_age.values())
    tied = [en for en, _ in AGE_STRATA_ORDER if counts_by_age.get(en, 0) == max_cnt]
    best_en = tied[0]
    best_pt = dict(AGE_STRATA_ORDER)[best_en]
    return {
        "ageEn": best_en,
        "agePt": best_pt,
        "count": int(max_cnt),
        "pct": round(max_cnt * 100.0 / total, 1),
        "tied_strata": tied,
    }


def compute_annual_analytics(
    monthly_payloads: Sequence[Dict[str, Any]],
    year: int = 2024,
    uf: str = "MG",
) -> Dict[str, Any]:
    """Compute real 12-month time series, annual reconciliation, and prevalence highlights.

    Each item in `monthly_payloads` may carry:
      - `month` (1..12) and `competency` ("YYYY-MM")
      - `validated_df`: DataFrame for accepted 0–17 AIHs of that competency (None if pending)
      - `audit`: optional execution/reconciliation dict (`raw_rows`, `after_munic_res_filter`, ...)
      - `execution_id`, `source_file`, `sha256`, `validation_status`
    """
    by_month_num: Dict[int, Dict[str, Any]] = {}
    for item in monthly_payloads:
        m = int(item["month"])
        if 1 <= m <= 12:
            by_month_num[m] = dict(item)

    monthly_series: List[Dict[str, Any]] = []
    validated_frames: List[pd.DataFrame] = []
    age_totals_capv: Dict[str, int] = {en: 0 for en, _ in AGE_STRATA_ORDER}
    age_totals_all: Dict[str, int] = {en: 0 for en, _ in AGE_STRATA_ORDER}

    raw_sum = 0
    moc_sum = 0
    accepted_sum = 0
    rej_geo_sum = 0
    rej_age_sum = 0
    rej_dates_sum = 0
    rej_qual_sum = 0
    rej_target_sum = 0
    rej_unique_sum = 0
    months_validated = 0
    all_reconciled = True

    for month_num, short_en, full_en, short_pt, full_pt in MONTH_NAMES:
        competency = f"{year:04d}-{month_num:02d}"
        entry = by_month_num.get(month_num)
        df = entry.get("validated_df") if entry else None
        audit = (entry.get("audit") or {}) if entry else {}
        is_validated = df is not None and entry is not None

        if not is_validated:
            monthly_series.append(
                {
                    "month": month_num,
                    "competency": competency,
                    "shortEn": short_en,
                    "fullEn": full_en,
                    "shortPt": short_pt,
                    "fullPt": full_pt,
                    "status": "PENDING",
                    "execution_id": None,
                    "raw_rows": 0,
                    "after_munic_res": 0,
                    "accepted_aihs": 0,
                    "chapter_v_aihs": 0,
                    "depressive_episodes": 0,
                    "mood_disorders": 0,
                    "other_chapter_v": 0,
                    "secondary_chapter_v_aihs": 0,
                    "self_harm_x60_x84": 0,
                    "mean_los_cap_v": None,
                    "mean_los_all": None,
                    "age_counts_all": {en: 0 for en, _ in AGE_STRATA_ORDER},
                    "age_counts_chapter_v": {en: 0 for en, _ in AGE_STRATA_ORDER},
                }
            )
            continue

        months_validated += 1
        df_copy = df.copy()
        df_copy["_COMPETENCY"] = competency
        validated_frames.append(df_copy)

        ep_m = compute_epidemiological_expansion(df_copy)
        cv_m = ep_m["chapter_v_by_age"]
        los_cohorts = ep_m["length_of_stay"]["cohorts"]

        acc_n = int(ep_m["total_accepted_aihs"])
        m_raw = int(audit.get("raw_rows", acc_n))
        m_moc = int(audit.get("after_munic_res_filter", acc_n))
        m_s1 = int(audit.get("rejected_stage_1_geography", max(0, m_raw - m_moc)))
        m_s2 = int(audit.get("rejected_stage_2_age", max(0, m_moc - acc_n)))
        m_s3 = int(audit.get("rejected_stage_3_dates", 0))
        m_s4 = int(audit.get("rejected_stage_4_quality", 0))
        m_tgt = int(audit.get("rejected_target_municipality", m_s2 + m_s3 + m_s4))
        m_uniq = int(audit.get("rejected_rows", m_raw - acc_n))
        if audit and audit.get("reconciliation_balanced") is False:
            all_reconciled = False

        raw_sum += m_raw
        moc_sum += m_moc
        accepted_sum += acc_n
        rej_geo_sum += m_s1
        rej_age_sum += m_s2
        rej_dates_sum += m_s3
        rej_qual_sum += m_s4
        rej_target_sum += m_tgt
        rej_unique_sum += m_uniq

        sub_map = {s["subgroupKey"]: int(s["total"]) for s in cv_m["subgroups"]}
        m_age_capv = {en: int(cv_m["age_totals"].get(en, 0)) for en, _ in AGE_STRATA_ORDER}
        faixa_series = df_copy["FAIXA_ETARIA"].astype(str) if "FAIXA_ETARIA" in df_copy.columns else pd.Series(dtype=str)
        m_age_all_vc = faixa_series.value_counts().to_dict()
        m_age_all = {en: int(m_age_all_vc.get(en, 0)) for en, _ in AGE_STRATA_ORDER}

        for en, _ in AGE_STRATA_ORDER:
            age_totals_capv[en] += m_age_capv[en]
            age_totals_all[en] += m_age_all[en]

        monthly_series.append(
            {
                "month": month_num,
                "competency": competency,
                "shortEn": short_en,
                "fullEn": full_en,
                "shortPt": short_pt,
                "fullPt": full_pt,
                "status": "VALIDATED",
                "execution_id": entry.get("execution_id"),
                "sha256": entry.get("sha256"),
                "raw_rows": m_raw,
                "after_munic_res": m_moc,
                "accepted_aihs": acc_n,
                "chapter_v_aihs": int(cv_m["total_chapter_v_primary_aihs"]),
                "depressive_episodes": sub_map.get("depressive_episodes", 0),
                "mood_disorders": sub_map.get("mood_disorders", 0),
                "other_chapter_v": sub_map.get("mental_behavioral_disorders", 0),
                "secondary_chapter_v_aihs": int(ep_m["secondary_chapter_v"]["secondary_chapter_v_aih_count"]),
                "self_harm_x60_x84": int(ep_m["self_harm_x60_x84"]["total_self_harm_aihs"]),
                "mean_los_cap_v": (los_cohorts.get("principal_chapter_v") or {}).get("mean_days"),
                "mean_los_all": (los_cohorts.get("all_accepted_aihs") or {}).get("mean_days"),
                "age_counts_all": m_age_all,
                "age_counts_chapter_v": m_age_capv,
            }
        )

    combined_df = pd.concat(validated_frames, ignore_index=True) if validated_frames else pd.DataFrame()
    if len(combined_df) > 0 and "N_AIH" in combined_df.columns:
        unique_n_aih_annual = int(combined_df["N_AIH"].astype("string").str.strip().replace("", pd.NA).dropna().nunique())
        cross_month_dup = max(0, int(len(combined_df)) - unique_n_aih_annual)
    else:
        unique_n_aih_annual = int(len(combined_df))
        cross_month_dup = 0

    ep_annual = compute_epidemiological_expansion(combined_df)

    # Filter validated months for peak calculations
    val_months = [m for m in monthly_series if m["status"] == "VALIDATED"]
    if val_months:
        max_capv_m = max(m["chapter_v_aihs"] for m in val_months)
        peak_capv_list = [m for m in val_months if m["chapter_v_aihs"] == max_capv_m]
        peak_month_capv = {
            "competency": peak_capv_list[0]["competency"],
            "shortEn": peak_capv_list[0]["shortEn"],
            "fullEn": peak_capv_list[0]["fullEn"],
            "shortPt": peak_capv_list[0]["shortPt"],
            "fullPt": peak_capv_list[0]["fullPt"],
            "chapter_v_aihs": int(max_capv_m),
            "pct_of_annual_capv": round(max_capv_m * 100.0 / max(1, ep_annual["chapter_v_by_age"]["total_chapter_v_primary_aihs"]), 1)
            if ep_annual["chapter_v_by_age"]["total_chapter_v_primary_aihs"] > 0
            else 0.0,
            "tied_months": [m["competency"] for m in peak_capv_list],
        }

        max_all_m = max(m["accepted_aihs"] for m in val_months)
        peak_all_list = [m for m in val_months if m["accepted_aihs"] == max_all_m]
        peak_month_all = {
            "competency": peak_all_list[0]["competency"],
            "shortEn": peak_all_list[0]["shortEn"],
            "fullEn": peak_all_list[0]["fullEn"],
            "shortPt": peak_all_list[0]["shortPt"],
            "fullPt": peak_all_list[0]["fullPt"],
            "accepted_aihs": int(max_all_m),
            "pct_of_annual_accepted": round(max_all_m * 100.0 / max(1, accepted_sum), 1),
            "tied_months": [m["competency"] for m in peak_all_list],
        }
    else:
        peak_month_capv = None
        peak_month_all = None

    dom_age_capv = _select_dominant_age_stratum(age_totals_capv)
    dom_age_all = _select_dominant_age_stratum(age_totals_all)

    if len(combined_df) > 0 and "DIAG_PRINC" in combined_df.columns:
        capv_mask = combined_df["DIAG_PRINC"].map(normalize_icd10_code).map(is_chapter_v_code)
        df_capv_annual = combined_df[capv_mask].copy()
    else:
        df_capv_annual = pd.DataFrame()

    overall_ranking = _rank_chapter_v_codes(df_capv_annual)

    if dom_age_capv["ageEn"] and len(df_capv_annual) > 0 and "FAIXA_ETARIA" in df_capv_annual.columns:
        df_dom_age_capv = df_capv_annual[
            df_capv_annual["FAIXA_ETARIA"].astype(str).str.strip() == dom_age_capv["ageEn"]
        ]
        dom_age_ranking = _rank_chapter_v_codes(df_dom_age_capv)
    else:
        dom_age_ranking = _rank_chapter_v_codes(pd.DataFrame())

    # Subgroup totals across the entire validated year
    subgroups_annual = ep_annual["chapter_v_by_age"]["subgroups"]
    if subgroups_annual and ep_annual["chapter_v_by_age"]["total_chapter_v_primary_aihs"] > 0:
        max_sub_cnt = max(s["total"] for s in subgroups_annual)
        top_sub = next(s for s in subgroups_annual if s["total"] == max_sub_cnt)
    else:
        top_sub = None

    return {
        "analytics_version": ANNUAL_ANALYTICS_VERSION,
        "year": int(year),
        "uf": uf.upper(),
        "months_expected": 12,
        "months_validated": months_validated,
        "coverage_complete_for_year": months_validated == 12,
        "monthly_series": monthly_series,
        "reconciliation_annual": {
            "raw_rows": raw_sum,
            "rejected_stage_1_geography": rej_geo_sum,
            "after_munic_res": moc_sum,
            "rejected_stage_2_age": rej_age_sum,
            "after_age_0_17": accepted_sum,
            "rejected_stage_3_dates": rej_dates_sum,
            "rejected_stage_4_quality": rej_qual_sum,
            "final_validated": accepted_sum,
            "rejected_target_municipality": rej_target_sum,
            "unique_rejected_records": rej_unique_sum,
            "reconciliation_balanced": all_reconciled and (raw_sum - rej_geo_sum == moc_sum) and (moc_sum - rej_target_sum == accepted_sum),
            "unique_n_aih_across_months": unique_n_aih_annual,
            "cross_month_repeated_n_aih_count": cross_month_dup,
        },
        "epidemiological_annual": ep_annual,
        "highlights": {
            "peak_month_chapter_v": peak_month_capv,
            "peak_month_all_pediatric": peak_month_all,
            "dominant_age_group_chapter_v": dom_age_capv,
            "dominant_age_group_all_pediatric": dom_age_all,
            "top_subgroup_chapter_v": top_sub,
            "top_in_dominant_age_group_chapter_v": dom_age_ranking,
            "overall_chapter_v_ranking": overall_ranking,
        },
    }


def load_annual_analytics_from_disk(
    year: int = 2024,
    uf: str = "MG",
    logs_dir: Path = Path("logs"),
    validated_dir: Path = Path("data/validated"),
) -> Dict[str, Any]:
    """Load validated monthly files & latest audit per competency from local repository storage."""
    history = read_execution_history(Path(logs_dir))
    latest_by_comp: Dict[str, Dict[str, Any]] = {}
    for event in history:
        comp = str(event.get("competency", ""))
        status = str(event.get("validation_status", ""))
        if not comp.startswith(f"{year:04d}-"):
            continue
        if status not in {"PASSED", "PASSED_WITH_WARNINGS"}:
            continue
        event_uf = str(event.get("uf", uf)).upper()
        if event_uf != uf.upper():
            continue
        # read_execution_history returns newest-first; keep first passing match per competency
        if comp not in latest_by_comp:
            latest_by_comp[comp] = event

    payloads: List[Dict[str, Any]] = []
    for month in range(1, 13):
        comp = f"{year:04d}-{month:02d}"
        event = latest_by_comp.get(comp)
        if not event:
            continue
        locs = (event.get("output_locations") or {}).get("validated") or {}
        pq_path = Path(locs["parquet"]) if locs.get("parquet") else Path(validated_dir) / f"RD{uf.upper()}{str(year)[-2:]}{month:02d}_validated.parquet"
        csv_path = Path(locs["csv"]) if locs.get("csv") else Path(validated_dir) / f"RD{uf.upper()}{str(year)[-2:]}{month:02d}_validated.csv"
        df: Optional[pd.DataFrame] = None
        if pq_path.exists():
            df = pd.read_parquet(pq_path)
        elif csv_path.exists():
            df = pd.read_csv(csv_path, dtype=str, low_memory=False)
        if df is not None:
            payloads.append(
                {
                    "month": month,
                    "competency": comp,
                    "validated_df": df,
                    "audit": event.get("reconciliation")
                    or {
                        "raw_rows": event.get("records_read", len(df)),
                        "after_munic_res_filter": event.get("after_munic_res", len(df)),
                        "rejected_rows": event.get("rejected_rows", 0),
                    },
                    "execution_id": event.get("execution_id"),
                    "source_file": event.get("source_file"),
                    "sha256": event.get("source_sha256"),
                    "validation_status": event.get("validation_status"),
                }
            )

    return compute_annual_analytics(payloads, year=year, uf=uf)
