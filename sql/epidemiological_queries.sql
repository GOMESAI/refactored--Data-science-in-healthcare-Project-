-- Stage 2: Analytical SQL Queries (Epidemiological Analysis — English Star Schema)
-- Guardrail: All counts reflect AIH / hospital admission billing events, never unique individuals.

-- 1. Annual frequency of accepted AIH records & Chapter V share (2015–2025)
SELECT
    year,
    COUNT(*) AS total_aih_records,
    COUNT(DISTINCT aih_hash_id) AS unique_aih_hashes,
    SUM(is_chapter_v_primary) AS chapter_v_primary_aihs,
    SUM(is_depressive_f32_f33) AS depressive_f32_f33_aihs
FROM fact_aih_admissions
GROUP BY year
ORDER BY year;

-- 2. Distribution by AIH type (IDENT) to separate initial/normal AIHs from continuations
SELECT
    year,
    ident_code,
    COUNT(*) AS total_records
FROM fact_aih_admissions
GROUP BY year, ident_code
ORDER BY year, ident_code;

-- 3. Demographic profile by sex and the 5 pediatric age strata (0 to 17 years)
SELECT
    age.stratum_en,
    f.sex_code,
    f.sex_label,
    COUNT(*) AS total_aih_records,
    SUM(f.is_chapter_v_primary) AS chapter_v_primary_aihs
FROM fact_aih_admissions f
JOIN dim_age_stratum age ON f.age_stratum_id = age.stratum_id
GROUP BY age.display_order, age.stratum_en, f.sex_code, f.sex_label
ORDER BY age.display_order, f.sex_code;

-- 4. Most frequent principal diagnoses (DIAG_PRINC) within Chapter V (F00–F99)
SELECT
    grp.group_name_en,
    f.diag_princ,
    COUNT(*) AS total_aih_records
FROM fact_aih_admissions f
LEFT JOIN dim_icd10_group grp ON f.icd10_group_id = grp.group_id
WHERE f.is_chapter_v_primary = 1
GROUP BY grp.group_name_en, f.diag_princ
ORDER BY total_aih_records DESC
LIMIT 25;

-- 5. Length of stay (DIAS_PERM) and total billed value (VAL_TOT) by year
SELECT
    year,
    COUNT(*) AS valid_records,
    ROUND(AVG(dias_perm), 2) AS mean_dias_perm,
    ROUND(SUM(val_tot), 2) AS sum_val_tot
FROM fact_aih_admissions
WHERE dias_perm IS NOT NULL AND val_tot IS NOT NULL
GROUP BY year
ORDER BY year;

-- 6. Clinical-age plausibility audit flags & sensitivity comparison (preserves raw records)
SELECT
    plausibility_flag,
    COUNT(*) AS total_aihs,
    SUM(is_chapter_v_primary) AS chapter_v_primary_aihs,
    SUM(is_depressive_f32_f33) AS depressive_f32_f33_aihs,
    SUM(has_x60_x84) AS self_harm_x60_x84_aihs
FROM fact_aih_admissions
GROUP BY plausibility_flag
ORDER BY total_aihs DESC;

-- 7. Secondary diagnosis completeness scorecard (DIAGSEC1..9 vs. principal chapter)
SELECT
    CASE
        WHEN diag_princ LIKE 'S%' OR diag_princ LIKE 'T%' THEN 'CHAPTER_XIX_S_T'
        WHEN is_chapter_v_primary = 1 THEN 'CHAPTER_V_F00_F99'
        ELSE 'OTHER_CHAPTERS'
    END AS principal_chapter,
    COUNT(*) AS total_aihs,
    SUM(has_any_secondary) AS with_any_secondary_aihs
FROM fact_aih_admissions
GROUP BY principal_chapter
ORDER BY total_aihs DESC;

-- 8. Bidirectional X60–X84 x Chapter V (F00–F99) cross-check (deduplicated by AIH record)
SELECT
    SUM(CASE WHEN has_x60_x84 = 1 AND is_chapter_v_primary = 1 THEN 1 ELSE 0 END) AS via1_capv_primary_with_x60_x84,
    SUM(CASE WHEN has_x60_x84 = 1 AND is_chapter_v_primary = 0 AND has_secondary_cap_v = 1 THEN 1 ELSE 0 END) AS via2_non_capv_with_x_and_f_secondary,
    SUM(CASE WHEN has_x60_x84 = 1 AND is_chapter_v_primary = 0 AND has_secondary_cap_v = 0 THEN 1 ELSE 0 END) AS group_b_x60_x84_isolated,
    SUM(has_x60_x84) AS total_unique_x60_x84_aihs
FROM fact_aih_admissions;

-- 9. Independent surveillance: undetermined intent (Y10–Y34) & drug poisoning (T36–T50)
SELECT
    SUM(has_y10_y34) AS undetermined_intent_y10_y34_aihs,
    SUM(is_drug_poisoning_t36_t50) AS drug_poisoning_t36_t50_aihs
FROM fact_aih_admissions;

-- 10. Factorial care profile: sex inversion, urgency, local care retention & LOS buckets in Chapter V
SELECT
    sex_label,
    care_urgency_code,
    in_municipality_care,
    los_bucket,
    quarter_label,
    COUNT(*) AS chapter_v_aihs
FROM fact_aih_admissions
WHERE is_chapter_v_primary = 1
GROUP BY sex_label, care_urgency_code, in_municipality_care, los_bucket, quarter_label
ORDER BY chapter_v_aihs DESC;
