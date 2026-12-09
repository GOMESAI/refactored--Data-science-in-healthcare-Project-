-- Stage 2: Data Modeling & Relational Schema (SIH/SUS Pediatric Mental Health)
-- Note: Public SIH/SUS records represent AIH / hospital admission events, NOT unique individuals.

CREATE TABLE IF NOT EXISTS dim_faixa_etaria (
    faixa_id        INTEGER PRIMARY KEY,
    faixa_label     VARCHAR(30) NOT NULL UNIQUE,
    ordem_exibicao  INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_grupo_cid10 (
    grupo_id        VARCHAR(50) PRIMARY KEY,
    grupo_nome      VARCHAR(120) NOT NULL,
    nota_cautela    TEXT
);

CREATE TABLE IF NOT EXISTS dim_tipo_aih (
    ident_codigo    VARCHAR(10) PRIMARY KEY,
    descricao       VARCHAR(100) NOT NULL -- Confirm exact SIH/SUS dictionary codes (normal vs. continuation)
);

CREATE TABLE IF NOT EXISTS fato_aih_internacoes (
    registro_id     INTEGER PRIMARY KEY,
    munic_res       VARCHAR(10) NOT NULL,
    munic_mov       VARCHAR(10),
    diag_princ      VARCHAR(10) NOT NULL,
    grupo_id        VARCHAR(50) REFERENCES dim_grupo_cid10(grupo_id),
    sexo            VARCHAR(20) NOT NULL,
    idade_anos      INTEGER NOT NULL CHECK (idade_anos BETWEEN 0 AND 17),
    faixa_id        INTEGER REFERENCES dim_faixa_etaria(faixa_id),
    dt_inter        DATE NOT NULL,
    dt_saida        DATE NOT NULL,
    ano_inter       INTEGER NOT NULL,
    dias_perm       INTEGER,
    val_tot         NUMERIC(12, 2),
    ident_codigo    VARCHAR(10) REFERENCES dim_tipo_aih(ident_codigo),
    CHECK (dt_saida >= dt_inter)
);
