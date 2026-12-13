-- Stage 2: Analytical SQL Queries (Epidemiological Analysis)
-- Guardrail: All counts reflect AIH / hospitalization records, never unique patients.

-- 1. Annual frequency of AIH records (verify 2025 monthly coverage before comparing trends)
SELECT
    ano_inter,
    COUNT(*) AS total_registros_aih
FROM fato_aih_internacoes
GROUP BY ano_inter
ORDER BY ano_inter;

-- 2. Distribution by AIH type (IDENT) to separate initial/normal AIHs from continuations
SELECT
    ano_inter,
    ident_codigo,
    COUNT(*) AS total_registros
FROM fato_aih_internacoes
GROUP BY ano_inter, ident_codigo
ORDER BY ano_inter, ident_codigo;

-- 3. Demographic profile by sex and the 5 age strata (0 to 17 years)
SELECT
    fe.faixa_label,
    f.sexo,
    COUNT(*) AS total_registros_aih
FROM fato_aih_internacoes f
JOIN dim_faixa_etaria fe ON f.faixa_id = fe.faixa_id
GROUP BY fe.ordem_exibicao, fe.faixa_label, f.sexo
ORDER BY fe.ordem_exibicao, f.sexo;

-- 4. Most frequent principal diagnoses (DIAG_PRINC) and target ICD-10 groups
SELECT
    g.grupo_nome,
    f.diag_princ,
    COUNT(*) AS total_registros_aih
FROM fato_aih_internacoes f
LEFT JOIN dim_grupo_cid10 g ON f.grupo_id = g.grupo_id
GROUP BY g.grupo_nome, f.diag_princ
ORDER BY total_registros_aih DESC;

-- 5. Length of stay (DIAS_PERM) and total value (VAL_TOT) — interpret only if validated as consistent
SELECT
    ano_inter,
    COUNT(*) AS registros_validos,
    AVG(dias_perm) AS media_dias_perm,
    SUM(val_tot) AS soma_val_tot
FROM fato_aih_internacoes
WHERE dias_perm IS NOT NULL AND val_tot IS NOT NULL
GROUP BY ano_inter
ORDER BY ano_inter;

-- 6. Clinical-age plausibility audit flags & sensitivity comparison (preserves raw records)
SELECT
    CASE
        WHEN f.idade_anos < 5 AND (f.diag_princ LIKE 'F1%' OR f.diag_princ LIKE 'F2%' OR f.diag_princ LIKE 'F3%')
            THEN 'AGE_CLINICAL_ANOMALY'
        WHEN f.idade_anos < 5 AND (
            COALESCE(f.diagsec1, '') BETWEEN 'X60' AND 'X84Z'
            OR f.diag_princ BETWEEN 'X60' AND 'X84Z'
        )
            THEN 'AGE_CLINICAL_ANOMALY'
        WHEN f.idade_anos >= 5 AND f.idade_anos < 10 AND (
            f.diag_princ LIKE 'F32%' OR f.diag_princ LIKE 'F33%'
            OR COALESCE(f.diagsec1, '') BETWEEN 'X60' AND 'X84Z'
        )
            THEN 'AGE_REVIEW_REQUIRED'
        ELSE 'PLAUSIBLE'
    END AS clinical_plausibility_flag,
    COUNT(DISTINCT f.n_aih) AS total_aihs_unicas
FROM fato_aih_internacoes f
GROUP BY 1
ORDER BY total_aihs_unicas DESC;

-- 7. Secondary diagnosis completeness scorecard (DIAGSEC1..9 vs. principal chapter)
SELECT
    CASE
        WHEN f.diag_princ LIKE 'S%' OR f.diag_princ LIKE 'T%' THEN 'CHAPTER_XIX_S_T'
        WHEN f.diag_princ LIKE 'F%' THEN 'CHAPTER_V_F00_F99'
        ELSE 'OTHER_CHAPTERS'
    END AS capitulo_principal,
    COUNT(DISTINCT f.n_aih) AS total_aihs,
    COUNT(DISTINCT CASE WHEN COALESCE(NULLIF(TRIM(f.diagsec1), '0000'), '') <> '' THEN f.n_aih END) AS com_diagsec1,
    COUNT(DISTINCT CASE WHEN COALESCE(NULLIF(TRIM(f.diagsec2), '0000'), '') <> '' THEN f.n_aih END) AS com_diagsec2
FROM fato_aih_internacoes f
GROUP BY 1
ORDER BY total_aihs DESC;

-- 8. Bidirectional X60–X84 x Chapter V (F00–F99) cross-check (deduplicated by n_aih)
SELECT
    COUNT(DISTINCT CASE
        WHEN f.diag_princ LIKE 'F%' AND (
            COALESCE(f.diagsec1, '') BETWEEN 'X60' AND 'X84Z'
            OR COALESCE(f.diagsec2, '') BETWEEN 'X60' AND 'X84Z'
        ) THEN f.n_aih
    END) AS via1_capv_primario_com_x_secundario,
    COUNT(DISTINCT CASE
        WHEN f.diag_princ NOT LIKE 'F%'
         AND (COALESCE(f.diagsec1, '') BETWEEN 'X60' AND 'X84Z' OR COALESCE(f.diagsec2, '') BETWEEN 'X60' AND 'X84Z')
         AND (COALESCE(f.diagsec1, '') LIKE 'F%' OR COALESCE(f.diagsec2, '') LIKE 'F%')
        THEN f.n_aih
    END) AS via2_nao_capv_com_x_e_f_secundarios,
    COUNT(DISTINCT CASE
        WHEN COALESCE(f.diagsec1, '') BETWEEN 'X60' AND 'X84Z'
          OR f.diag_princ BETWEEN 'X60' AND 'X84Z'
        THEN f.n_aih
    END) AS total_x60_x84_unico
FROM fato_aih_internacoes f;

-- 9. Independent surveillance: undetermined intent (Y10–Y34) & drug poisoning (T36–T50, excluding T63 venom)
SELECT
    CASE
        WHEN COALESCE(f.diagsec1, '') BETWEEN 'Y10' AND 'Y34Z' OR f.diag_princ BETWEEN 'Y10' AND 'Y34Z'
            THEN 'UNDETERMINED_INTENT_Y10_Y34'
        WHEN f.diag_princ >= 'T36' AND f.diag_princ < 'T51'
            THEN 'DRUG_POISONING_T36_T50'
        ELSE 'OUTRO'
    END AS camada_vigilancia,
    COUNT(DISTINCT f.n_aih) AS total_aihs_unicas
FROM fato_aih_internacoes f
GROUP BY 1
HAVING camada_vigilancia <> 'OUTRO';
