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
