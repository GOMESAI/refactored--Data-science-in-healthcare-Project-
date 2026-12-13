# Pilot Extraction Technical Report

- **Execution ID:** `exec-20261213T004848Z-df04e0`
- **Timestamp (UTC):** 2026-12-13T00:51:51+00:00
- **Pipeline / Rules Version:** `1.1.0` / `2024.1-pilot-verified`
- **State / Competency:** `MG` / `2024-12`
- **Source File:** `data\raw\sihsus\RDMG2412.dbc` (9666160 bytes)
- **Source SHA-256:** `fb8f9fd912c1ae6f2e6c4bfe36b89c837b9370632df47f21e8a60a2937b9e30a`
- **Decompression Verified:** `True`
- **Source URL:** `ftp://ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/RDMG2412.dbc`
- **Extraction Mode:** `PILOT_DOWNLOAD`
- **Validation Status:** `PASSED`
- **Reconciliation Balanced:** `True`

## 1. Stage-by-Stage Mathematical Reconciliation

| Processing Stage | Records Remaining | Rejected in Stage | Mathematical Verification |
| --- | ---: | ---: | --- |
| Stage 0 · Raw AIH records read (`MG`) | 123002 | 0 | Input total |
| Stage 1 · Primary geography (`MUNIC_RES` filter) | 2873 | 120129 | `123002 - 120129 = 2873` |
| Stage 2 · Age range `0–17` (`COD_IDADE` + `IDADE`) | 434 | 2439 | `2873 - 2439 = 434` |
| Stage 3 · Date consistency (`DT_SAIDA >= DT_INTER`) | 434 | 0 | `434 - 0 = 434` |
| Stage 4 · Core quality (`DIAG_PRINC` & `IDENT` non-blank) | 434 | 0 | `434 - 0 = 434` |
| **Target Municipality Rejected (`Stages 2 + 3 + 4`)** | — | **2439** | `2873 - 434 = 2439` |
| **All-Stage Unique Rejected Records (`Stages 1..4`)** | — | **122568** | `123002 - 434 = 122568` |

- **Records failing multiple rules simultaneously:** `105200` overall (`0` within target municipality).
- **Date Audit Diagnostics:** missing/unparseable overall=`0` (target=`0`), `DT_SAIDA < DT_INTER` overall=`0` (target=`0`).

### Exclusion Categories (A–E Traceability)

| Category | Count | Scope Note |
| --- | ---: | --- |
| A. Geographic exclusions (`STAGE_1_GEOGRAPHY`) | 120129 | Outside target `MUNIC_RES` |
| B. Age exclusions (`STAGE_2_AGE`) | 2439 | Within target `MUNIC_RES`, outside 0–17 |
| C. Temporal date rejections (`STAGE_3_DATES`) | 0 | Missing dates or `DT_SAIDA < DT_INTER` |
| D. Data integrity / quality rejections (`STAGE_4_QUALITY`) | 0 | Missing/blank core `DIAG_PRINC` or `IDENT` |
| E. Other methodological rejections | 0 | None applied in pilot |

### Rejection Events by Quality Rule (Event Counts vs. Unique Rejected Records)

| Quality Rule | All-Record Rule Events | Target-Municipality Rule Events |
| --- | ---: | ---: |
| `MUNIC_RES_MISMATCH` | 120129 | 0 |
| `AGE_OUT_OF_RANGE_OR_INVALID` | 107639 | 2439 |
| `INVALID_OR_INCONSISTENT_DATES` | 0 | 0 |
| `DATA_INTEGRITY_OR_MISSING_CORE` | 0 | 0 |

## 2. Observed Columns in Source File

`UF_ZI`, `ANO_CMPT`, `MES_CMPT`, `ESPEC`, `CGC_HOSP`, `N_AIH`, `IDENT`, `CEP`, `MUNIC_RES`, `NASC`, `SEXO`, `UTI_MES_IN`, `UTI_MES_AN`, `UTI_MES_AL`, `UTI_MES_TO`, `MARCA_UTI`, `UTI_INT_IN`, `UTI_INT_AN`, `UTI_INT_AL`, `UTI_INT_TO`, `DIAR_ACOM`, `QT_DIARIAS`, `PROC_SOLIC`, `PROC_REA`, `VAL_SH`, `VAL_SP`, `VAL_SADT`, `VAL_RN`, `VAL_ACOMP`, `VAL_ORTP`, `VAL_SANGUE`, `VAL_SADTSR`, `VAL_TRANSP`, `VAL_OBSANG`, `VAL_PED1AC`, `VAL_TOT`, `VAL_UTI`, `US_TOT`, `DT_INTER`, `DT_SAIDA`, `DIAG_PRINC`, `DIAG_SECUN`, `COBRANCA`, `NATUREZA`, `NAT_JUR`, `GESTAO`, `RUBRICA`, `IND_VDRL`, `MUNIC_MOV`, `COD_IDADE`, `IDADE`, `DIAS_PERM`, `MORTE`, `NACIONAL`, `NUM_PROC`, `CAR_INT`, `TOT_PT_SP`, `CPF_AUT`, `HOMONIMO`, `NUM_FILHOS`, `INSTRU`, `CID_NOTIF`, `CONTRACEP1`, `CONTRACEP2`, `GESTRISCO`, `INSC_PN`, `SEQ_AIH5`, `CBOR`, `CNAER`, `VINCPREV`, `GESTOR_COD`, `GESTOR_TP`, `GESTOR_CPF`, `GESTOR_DT`, `CNES`, `CNPJ_MANT`, `INFEHOSP`, `CID_ASSO`, `CID_MORTE`, `COMPLEX`, `FINANC`, `FAEC_TP`, `REGCT`, `RACA_COR`, `ETNIA`, `SEQUENCIA`, `REMESSA`, `AUD_JUST`, `SIS_JUST`, `VAL_SH_FED`, `VAL_SP_FED`, `VAL_SH_GES`, `VAL_SP_GES`, `VAL_UCI`, `MARCA_UCI`, `DIAGSEC1`, `DIAGSEC2`, `DIAGSEC3`, `DIAGSEC4`, `DIAGSEC5`, `DIAGSEC6`, `DIAGSEC7`, `DIAGSEC8`, `DIAGSEC9`, `TPDISEC1`, `TPDISEC2`, `TPDISEC3`, `TPDISEC4`, `TPDISEC5`, `TPDISEC6`, `TPDISEC7`, `TPDISEC8`, `TPDISEC9`

## 3. Automated Validation Checks

| Check | Status | Detail |
| --- | --- | --- |
| `non_empty_dataset` | PASS | 434 rows |
| `mandatory_fields` | PASS | All 7 core fields present |
| `supplementary_fields` | PASS | All supplementary fields present |
| `age_range_0_17` | PASS | All ages within 0–17 |
| `date_consistency` | PASS | All admission/discharge dates valid |
| `munic_res_filter` | PASS | All rows match MUNIC_RES=314330 |
| `missing_values` | PASS | No null values in dataset |
| `ident_continuity` | PASS | Single IDENT code: {'1': 434} |
| `dias_perm_consistency` | PASS | All DIAS_PERM values >= 0 |
| `val_tot_consistency` | PASS | All VAL_TOT values >= 0 |

### Blocking Errors
- None

### Non-Blocking Warnings
- None

## 4. Output Locations
```json
{
  "raw_converted": {
    "csv": "data\\processed\\RDMG2412_raw.csv",
    "parquet": "data\\processed\\RDMG2412_raw.parquet"
  },
  "validated": {
    "csv": "data\\validated\\RDMG2412_validated.csv",
    "parquet": "data\\validated\\RDMG2412_validated.parquet"
  },
  "rejected": {
    "csv": "data\\validated\\RDMG2412_rejected.csv"
  }
}
```

## 5. Epidemiological Expansion & Length of Stay (`DIAS_PERM`)

- **Total Accepted AIHs (`unique N_AIH`):** `434`
- **Chapter V (`F00–F99`) Principal Diagnosis:** `13`
- **AIHs with Secondary Chapter V Diagnoses (non-primary):** `0`
- **Any Chapter V (deduplicated union):** `13`
- **Self-Inflicted Injury (`X60–X84`) Independent Dimension:** `0` *(overlap with primary Cap. V = `0`)*
- **Valid `DIAS_PERM` Records:** `434` / `434` (`reconciliation_consistent = True`)

| Chapter V Subgroup | AIHs | Valid LOS (`n`) | Total Days | Mean Days | Median Days | Min–Max |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Depressive episodes (F32–F33) | 4 | 4 | 12 | 3.0 | 2.5 | 2–5 |
| Other mood disorders (F30–F31, F34–F39) | 0 | 0 | 0 | N/A | N/A | N/A–N/A |
| Other Chapter V disorders (F00–F29, F40–F99) | 9 | 9 | 61 | 6.78 | 3.0 | 1–27 |
