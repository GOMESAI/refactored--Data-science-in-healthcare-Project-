-- Stage 2: Enterprise Relational Star Schema (SIH/SUS Pediatric Mental Health, Montes Claros/MG 0–17)
-- Guardrail: Records represent AIH / hospital billing admissions, NEVER unique longitudinal patients.
-- LGPD by Design: Raw 13-digit N_AIH, full birth day (NASC), CEP, and CPF_AUT are strictly excluded.

CREATE TABLE IF NOT EXISTS dim_calendar (
    competency      TEXT PRIMARY KEY,
    year            INTEGER NOT NULL,
    month           INTEGER NOT NULL CHECK (month BETWEEN 1 AND 12),
    quarter_label   TEXT NOT NULL,
    semester_label  TEXT NOT NULL,
    pandemic_phase  TEXT NOT NULL,
    coverage_status TEXT NOT NULL DEFAULT 'PENDING'
);

CREATE TABLE IF NOT EXISTS dim_age_stratum (
    stratum_id      INTEGER PRIMARY KEY,
    stratum_en      TEXT NOT NULL UNIQUE,
    stratum_pt      TEXT NOT NULL,
    display_order   INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_icd10_group (
    group_id          TEXT PRIMARY KEY,
    group_name_en     TEXT NOT NULL,
    group_name_pt     TEXT NOT NULL,
    methodological_note TEXT
);

CREATE TABLE IF NOT EXISTS dim_aih_type (
    ident_code      TEXT PRIMARY KEY,
    description_en  TEXT NOT NULL,
    description_pt  TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_clinical_plausibility (
    plausibility_flag TEXT PRIMARY KEY,
    severity          TEXT NOT NULL,
    description_en    TEXT NOT NULL,
    description_pt    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS fact_aih_admissions (
    record_pk               TEXT PRIMARY KEY,
    aih_hash_id             TEXT NOT NULL,
    competency              TEXT NOT NULL REFERENCES dim_calendar(competency),
    year                    INTEGER NOT NULL,
    month                   INTEGER NOT NULL,
    quarter_label           TEXT NOT NULL,
    munic_res               TEXT NOT NULL,
    munic_mov               TEXT,
    in_municipality_care    INTEGER NOT NULL DEFAULT 0,
    diag_princ              TEXT NOT NULL,
    diag_princ_cat3         TEXT NOT NULL,
    icd10_group_id          TEXT REFERENCES dim_icd10_group(group_id),
    is_chapter_v_primary    INTEGER NOT NULL DEFAULT 0,
    is_depressive_f32_f33   INTEGER NOT NULL DEFAULT 0,
    sex_code                TEXT NOT NULL,
    sex_label               TEXT NOT NULL,
    cod_idade               TEXT,
    idade_anos              REAL NOT NULL CHECK (idade_anos >= 0 AND idade_anos <= 17),
    age_stratum_id          INTEGER REFERENCES dim_age_stratum(stratum_id),
    dt_inter                TEXT NOT NULL,
    dt_saida                TEXT NOT NULL,
    admission_year          INTEGER,
    dias_perm               INTEGER,
    los_bucket              TEXT NOT NULL,
    val_tot                 REAL,
    ident_code              TEXT REFERENCES dim_aih_type(ident_code),
    care_urgency_code       TEXT,
    ward_specialty_code     TEXT,
    cnes_code               TEXT,
    mortality_flag          INTEGER NOT NULL DEFAULT 0,
    plausibility_flag       TEXT NOT NULL REFERENCES dim_clinical_plausibility(plausibility_flag),
    plausibility_rule_id    TEXT,
    has_any_secondary       INTEGER NOT NULL DEFAULT 0,
    has_secondary_cap_v     INTEGER NOT NULL DEFAULT 0,
    has_x60_x84             INTEGER NOT NULL DEFAULT 0,
    has_y10_y34             INTEGER NOT NULL DEFAULT 0,
    is_drug_poisoning_t36_t50 INTEGER NOT NULL DEFAULT 0,
    CHECK (dt_saida >= dt_inter)
);

CREATE TABLE IF NOT EXISTS fact_secondary_diagnoses (
    sec_id               INTEGER PRIMARY KEY AUTOINCREMENT,
    record_pk            TEXT NOT NULL REFERENCES fact_aih_admissions(record_pk),
    aih_hash_id          TEXT NOT NULL,
    competency           TEXT NOT NULL,
    diag_position        TEXT NOT NULL,
    icd10_code           TEXT NOT NULL,
    tpdisec_code         TEXT,
    is_chapter_v         INTEGER NOT NULL DEFAULT 0,
    is_x60_x84           INTEGER NOT NULL DEFAULT 0,
    is_y10_y34           INTEGER NOT NULL DEFAULT 0,
    external_cause_group TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_fact_aih_comp ON fact_aih_admissions(competency);
CREATE INDEX IF NOT EXISTS idx_fact_aih_year ON fact_aih_admissions(year);
CREATE INDEX IF NOT EXISTS idx_fact_aih_capv ON fact_aih_admissions(is_chapter_v_primary);
CREATE INDEX IF NOT EXISTS idx_fact_aih_age ON fact_aih_admissions(age_stratum_id);
CREATE INDEX IF NOT EXISTS idx_fact_aih_plaus ON fact_aih_admissions(plausibility_flag);
CREATE INDEX IF NOT EXISTS idx_fact_sec_rec ON fact_secondary_diagnoses(record_pk);
CREATE INDEX IF NOT EXISTS idx_fact_sec_code ON fact_secondary_diagnoses(icd10_code);
