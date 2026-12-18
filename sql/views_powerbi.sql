-- Stage 2 / 3 Analytical SQL Views for Power BI & Automated Reconciliation
-- Compatible with SQLite and standard SQL engines.

DROP VIEW IF EXISTS vw_bi_fact_aih;
CREATE VIEW vw_bi_fact_aih AS
SELECT
    f.record_pk,
    f.aih_hash_id,
    f.competency,
    f.year,
    f.month,
    f.quarter_label,
    cal.semester_label,
    cal.pandemic_phase,
    f.munic_res,
    f.munic_mov,
    f.in_municipality_care,
    f.diag_princ,
    f.diag_princ_cat3,
    f.icd10_group_id,
    grp.group_name_en,
    grp.group_name_pt,
    f.is_chapter_v_primary,
    f.is_depressive_f32_f33,
    f.sex_code,
    f.sex_label,
    f.cod_idade,
    f.idade_anos,
    f.age_stratum_id,
    age.stratum_en,
    age.stratum_pt,
    age.display_order AS age_order,
    f.dt_inter,
    f.dt_saida,
    f.admission_year,
    f.dias_perm,
    f.los_bucket,
    f.val_tot,
    f.ident_code,
    aih.description_en AS ident_description_en,
    f.care_urgency_code,
    f.ward_specialty_code,
    f.cnes_code,
    f.mortality_flag,
    f.plausibility_flag,
    pl.severity AS plausibility_severity,
    f.plausibility_rule_id,
    f.has_any_secondary,
    f.has_secondary_cap_v,
    f.has_x60_x84,
    f.has_y10_y34,
    f.is_drug_poisoning_t36_t50
FROM fact_aih_admissions f
LEFT JOIN dim_calendar cal ON f.competency = cal.competency
LEFT JOIN dim_age_stratum age ON f.age_stratum_id = age.stratum_id
LEFT JOIN dim_icd10_group grp ON f.icd10_group_id = grp.group_id
LEFT JOIN dim_aih_type aih ON f.ident_code = aih.ident_code
LEFT JOIN dim_clinical_plausibility pl ON f.plausibility_flag = pl.plausibility_flag;

DROP VIEW IF EXISTS vw_bi_monthly_series;
CREATE VIEW vw_bi_monthly_series AS
SELECT
    c.competency,
    c.year,
    c.month,
    c.quarter_label,
    c.pandemic_phase,
    c.coverage_status,
    COUNT(f.record_pk) AS accepted_aihs,
    COUNT(DISTINCT f.aih_hash_id) AS unique_aih_hashes,
    COALESCE(SUM(f.is_chapter_v_primary), 0) AS chapter_v_primary_aihs,
    COALESCE(SUM(f.is_depressive_f32_f33), 0) AS depressive_f32_f33_aihs,
    COALESCE(SUM(f.has_x60_x84), 0) AS self_harm_x60_x84_aihs,
    COALESCE(SUM(f.has_y10_y34), 0) AS undetermined_y10_y34_aihs,
    COALESCE(SUM(f.is_drug_poisoning_t36_t50), 0) AS drug_poisoning_t36_t50_aihs,
    AVG(CASE WHEN f.is_chapter_v_primary = 1 THEN f.dias_perm END) AS mean_los_chapter_v,
    AVG(f.dias_perm) AS mean_los_all_pediatric
FROM dim_calendar c
LEFT JOIN fact_aih_admissions f ON c.competency = f.competency
GROUP BY c.competency, c.year, c.month, c.quarter_label, c.pandemic_phase, c.coverage_status
ORDER BY c.competency;

DROP VIEW IF EXISTS vw_bi_chapter_v_by_age;
CREATE VIEW vw_bi_chapter_v_by_age AS
SELECT
    f.icd10_group_id,
    grp.group_name_en,
    grp.group_name_pt,
    age.stratum_id,
    age.stratum_en,
    age.stratum_pt,
    age.display_order,
    COUNT(*) AS aih_count,
    SUM(CASE WHEN f.plausibility_flag = 'PLAUSIBLE' THEN 1 ELSE 0 END) AS plausible_aih_count,
    AVG(f.dias_perm) AS mean_dias_perm
FROM fact_aih_admissions f
JOIN dim_age_stratum age ON f.age_stratum_id = age.stratum_id
JOIN dim_icd10_group grp ON f.icd10_group_id = grp.group_id
WHERE f.is_chapter_v_primary = 1
GROUP BY f.icd10_group_id, grp.group_name_en, grp.group_name_pt, age.stratum_id, age.stratum_en, age.stratum_pt, age.display_order
ORDER BY f.icd10_group_id, age.display_order;

DROP VIEW IF EXISTS vw_bi_plausibility_sensitivity;
CREATE VIEW vw_bi_plausibility_sensitivity AS
SELECT
    f.plausibility_flag,
    pl.severity,
    COUNT(*) AS total_aihs,
    SUM(f.is_chapter_v_primary) AS chapter_v_primary_aihs,
    SUM(f.is_depressive_f32_f33) AS depressive_f32_f33_aihs,
    SUM(f.has_x60_x84) AS self_harm_x60_x84_aihs
FROM fact_aih_admissions f
JOIN dim_clinical_plausibility pl ON f.plausibility_flag = pl.plausibility_flag
GROUP BY f.plausibility_flag, pl.severity
ORDER BY total_aihs DESC;

DROP VIEW IF EXISTS vw_bi_secondary_surveillance;
CREATE VIEW vw_bi_secondary_surveillance AS
SELECT
    SUM(CASE WHEN is_chapter_v_primary = 0 AND has_secondary_cap_v = 1 THEN 1 ELSE 0 END) AS secondary_chapter_v_aihs,
    SUM(CASE WHEN has_x60_x84 = 1 AND (is_chapter_v_primary = 1 OR has_secondary_cap_v = 1) THEN 1 ELSE 0 END) AS x60_x84_linked_capv_aihs,
    SUM(CASE WHEN has_x60_x84 = 1 AND is_chapter_v_primary = 0 AND has_secondary_cap_v = 0 THEN 1 ELSE 0 END) AS x60_x84_isolated_aihs,
    SUM(has_x60_x84) AS total_self_harm_x60_x84_aihs,
    SUM(has_y10_y34) AS total_undetermined_y10_y34_aihs,
    SUM(is_drug_poisoning_t36_t50) AS total_drug_poisoning_t36_t50_aihs
FROM fact_aih_admissions;

DROP VIEW IF EXISTS vw_bi_diagsec_completeness;
CREATE VIEW vw_bi_diagsec_completeness AS
WITH sec_agg AS (
    SELECT
        record_pk,
        MAX(CASE WHEN diag_position = 'DIAGSEC1' THEN 1 ELSE 0 END) AS has_ds1,
        MAX(
            CASE
                WHEN diag_position IN ('DIAGSEC2','DIAGSEC3','DIAGSEC4','DIAGSEC5','DIAGSEC6','DIAGSEC7','DIAGSEC8','DIAGSEC9')
                THEN 1
                ELSE 0
            END
        ) AS has_ds2_9
    FROM fact_secondary_diagnoses
    GROUP BY record_pk
)
SELECT
    COUNT(*) AS total_accepted_aihs,
    COALESCE(SUM(COALESCE(sa.has_ds1, 0)), 0) AS diagsec1_filled_aihs,
    COALESCE(SUM(COALESCE(sa.has_ds2_9, 0)), 0) AS diagsec2_to_9_filled_aihs,
    SUM(CASE WHEN (f.diag_princ LIKE 'S%' OR f.diag_princ LIKE 'T%') THEN 1 ELSE 0 END) AS st_primary_total,
    SUM(CASE WHEN (f.diag_princ LIKE 'S%' OR f.diag_princ LIKE 'T%') AND f.has_any_secondary = 1 THEN 1 ELSE 0 END) AS st_primary_with_secondary,
    SUM(f.is_chapter_v_primary) AS capv_primary_total,
    SUM(CASE WHEN f.is_chapter_v_primary = 1 AND f.has_any_secondary = 1 THEN 1 ELSE 0 END) AS capv_primary_with_secondary
FROM fact_aih_admissions f
LEFT JOIN sec_agg sa ON f.record_pk = sa.record_pk;

DROP VIEW IF EXISTS vw_bi_factorial_profile;
CREATE VIEW vw_bi_factorial_profile AS
SELECT
    f.year,
    f.quarter_label,
    f.sex_code,
    f.sex_label,
    age.stratum_en,
    age.display_order AS age_order,
    f.is_chapter_v_primary,
    f.is_depressive_f32_f33,
    f.care_urgency_code,
    f.in_municipality_care,
    f.ward_specialty_code,
    f.los_bucket,
    f.mortality_flag,
    COUNT(*) AS aih_count,
    AVG(f.dias_perm) AS mean_dias_perm,
    SUM(f.val_tot) AS sum_val_tot
FROM fact_aih_admissions f
LEFT JOIN dim_age_stratum age ON f.age_stratum_id = age.stratum_id
GROUP BY
    f.year, f.quarter_label, f.sex_code, f.sex_label, age.stratum_en, age.display_order,
    f.is_chapter_v_primary, f.is_depressive_f32_f33, f.care_urgency_code, f.in_municipality_care,
    f.ward_specialty_code, f.los_bucket, f.mortality_flag;
