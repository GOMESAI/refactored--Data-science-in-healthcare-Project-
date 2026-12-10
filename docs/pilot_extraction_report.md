# Pilot Extraction Technical Report

- **Execution ID:** `exec-20261209T235811Z-5fed10`
- **Timestamp (UTC):** 2026-12-10T00:00:09+00:00
- **Source File:** `data\raw\sihsus\RDMG2401.dbc`
- **Competency:** `2024-01`
- **Extraction Mode:** `PILOT_DOWNLOAD`
- **Validation Status:** `PASSED`

## 1. Record & Audit Counts

| Metric | Count |
| --- | ---: |
| Raw records read from DBC | 122143 |
| After `MUNIC_RES` filter | 2803 |
| After `0–17` age filter | 407 |
| After date consistency validation | 407 |
| Rejected records (saved separately) | 121736 |

## 2. Observed Columns in Source File

`UF_ZI`, `ANO_CMPT`, `MES_CMPT`, `ESPEC`, `CGC_HOSP`, `N_AIH`, `IDENT`, `CEP`, `MUNIC_RES`, `NASC`, `SEXO`, `UTI_MES_IN`, `UTI_MES_AN`, `UTI_MES_AL`, `UTI_MES_TO`, `MARCA_UTI`, `UTI_INT_IN`, `UTI_INT_AN`, `UTI_INT_AL`, `UTI_INT_TO`, `DIAR_ACOM`, `QT_DIARIAS`, `PROC_SOLIC`, `PROC_REA`, `VAL_SH`, `VAL_SP`, `VAL_SADT`, `VAL_RN`, `VAL_ACOMP`, `VAL_ORTP`, `VAL_SANGUE`, `VAL_SADTSR`, `VAL_TRANSP`, `VAL_OBSANG`, `VAL_PED1AC`, `VAL_TOT`, `VAL_UTI`, `US_TOT`, `DT_INTER`, `DT_SAIDA`, `DIAG_PRINC`, `DIAG_SECUN`, `COBRANCA`, `NATUREZA`, `NAT_JUR`, `GESTAO`, `RUBRICA`, `IND_VDRL`, `MUNIC_MOV`, `COD_IDADE`, `IDADE`, `DIAS_PERM`, `MORTE`, `NACIONAL`, `NUM_PROC`, `CAR_INT`, `TOT_PT_SP`, `CPF_AUT`, `HOMONIMO`, `NUM_FILHOS`, `INSTRU`, `CID_NOTIF`, `CONTRACEP1`, `CONTRACEP2`, `GESTRISCO`, `INSC_PN`, `SEQ_AIH5`, `CBOR`, `CNAER`, `VINCPREV`, `GESTOR_COD`, `GESTOR_TP`, `GESTOR_CPF`, `GESTOR_DT`, `CNES`, `CNPJ_MANT`, `INFEHOSP`, `CID_ASSO`, `CID_MORTE`, `COMPLEX`, `FINANC`, `FAEC_TP`, `REGCT`, `RACA_COR`, `ETNIA`, `SEQUENCIA`, `REMESSA`, `AUD_JUST`, `SIS_JUST`, `VAL_SH_FED`, `VAL_SP_FED`, `VAL_SH_GES`, `VAL_SP_GES`, `VAL_UCI`, `MARCA_UCI`, `DIAGSEC1`, `DIAGSEC2`, `DIAGSEC3`, `DIAGSEC4`, `DIAGSEC5`, `DIAGSEC6`, `DIAGSEC7`, `DIAGSEC8`, `DIAGSEC9`, `TPDISEC1`, `TPDISEC2`, `TPDISEC3`, `TPDISEC4`, `TPDISEC5`, `TPDISEC6`, `TPDISEC7`, `TPDISEC8`, `TPDISEC9`

## 3. Automated Validation Checks

| Check | Status | Detail |
| --- | --- | --- |
| `non_empty_dataset` | PASS | 407 rows |
| `mandatory_fields` | PASS | All 7 core fields present |
| `supplementary_fields` | PASS | All supplementary fields present |
| `age_range_0_17` | PASS | All ages within 0–17 |
| `date_consistency` | PASS | All admission/discharge dates valid |
| `munic_res_filter` | PASS | All rows match MUNIC_RES=314330 |
| `missing_values` | PASS | No null values in dataset |
| `ident_continuity` | PASS | Single IDENT code: {'1': 407} |

### Blocking Errors
- None

### Non-Blocking Warnings
- None

## 4. Output Locations
```json
{
  "raw_converted": {
    "csv": "data\\processed\\RDMG2401_raw.csv",
    "parquet": "data\\processed\\RDMG2401_raw.parquet"
  },
  "validated": {
    "csv": "data\\validated\\RDMG2401_validated.csv",
    "parquet": "data\\validated\\RDMG2401_validated.parquet"
  },
  "rejected": {
    "csv": "data\\validated\\RDMG2401_rejected.csv"
  }
}
```
