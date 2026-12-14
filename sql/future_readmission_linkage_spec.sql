-- ============================================================================
-- TEMPLATE SPECIFICATION ONLY (DO NOT EXECUTE ON PUBLIC SIH/SUS RD TABLES)
-- Future Longitudinal Readmission Readiness Query (Requires CEP/CONEP & CNS Token)
-- ============================================================================
--
-- METHODOLOGICAL & PRIVACY GUARDRAIL:
--   Public DATASUS SIH/SUS Reduced AIH (RD*.dbc) microdata DO NOT contain an
--   individual longitudinal patient key (AIH != Patient). Attempting linkage
--   via NASC + SEXO + MUNIC_RES violates epidemiological accuracy and child
--   privacy protections (LGPD Art. 14, ECA Digital Lei 15.211/2025).
--
-- PREREQUISITES BEFORE ANY EXECUTION:
--   1. Approved Institutional Ethics Protocol (CEP/CONEP).
--   2. Restricted non-public environment with cryptographically salted CNS token.
--   3. Separate handling of continuation stays (IDENT = '5') vs. new episodes.

/*
WITH ordered_episodes AS (
    SELECT
        authorized_patient_token,
        n_aih,
        ident_code,
        diag_princ,
        dt_inter,
        dt_saida,
        LAG(dt_saida) OVER (
            PARTITION BY authorized_patient_token
            ORDER BY dt_inter, n_aih
        ) AS prev_discharge_date,
        LAG(n_aih) OVER (
            PARTITION BY authorized_patient_token
            ORDER BY dt_inter, n_aih
        ) AS prev_n_aih
    FROM restricted_authorized_sih_episodes
    WHERE ident_code = '1'
      AND munic_res = '314330'
      AND idade_anos BETWEEN 0 AND 17
)
SELECT
    n_aih,
    diag_princ,
    dt_inter,
    prev_discharge_date,
    CAST(julianday(dt_inter) - julianday(prev_discharge_date) AS INTEGER) AS days_since_last_discharge,
    CASE
        WHEN prev_discharge_date IS NULL THEN 'INDEX_ADMISSION'
        WHEN julianday(dt_inter) - julianday(prev_discharge_date) <= 30 THEN 'READMISSION_30D'
        WHEN julianday(dt_inter) - julianday(prev_discharge_date) <= 90 THEN 'READMISSION_90D'
        WHEN julianday(dt_inter) - julianday(prev_discharge_date) <= 365 THEN 'READMISSION_365D'
        ELSE 'LATER_REHOSPITALIZATION'
    END AS readmission_window_class
FROM ordered_episodes;
*/
