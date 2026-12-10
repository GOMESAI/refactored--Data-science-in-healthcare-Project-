# Data Dictionary — SIH/SUS Hospital Admission Fields

> **Validation Rule:** Do not assume all 10 fields are available in every export format (e.g., summarized TabNet views vs. SIH/SUS `RD` microdata). Confirm each field's presence, data type, and encoding during the **Pre-Extraction** and **Week 1 Pilot Extraction** phases.

| Field | Expected Description | Expected Role in Pipeline | Observed Format / Encoding (Pilot `RDMG2401.dbc`) | Validation Status |
| --- | --- | --- | --- | --- |
| `MUNIC_RES` | Municipality of residence | Primary geographic filter (Montes Claros/MG) | 6-digit IBGE string; Montes Claros = `314330` (2,803 rows in pilot) | Verified (pilot 2024-01) |
| `MUNIC_MOV` | Municipality of hospitalization | Optional supplementary analysis only | 6-digit IBGE string; Montes Claros = `314330` (4,288 rows in pilot) | Verified (pilot 2024-01) |
| `DIAG_PRINC` | Principal diagnosis (ICD-10) | Diagnostic classification & grouping | 3–4 char uppercase ICD-10 string (`O800`, `F328`, etc.). Note: `DIAG_SECUN` is zero-filled (`0000`); real secondary diagnoses are in `DIAGSEC1..DIAGSEC9` | Verified (pilot 2024-01) |
| `SEXO` | Patient sex | Demographic stratification | String codes `'1'` (Male) and `'3'` (Female) in RD microdata (not `'2'`) | Verified (pilot 2024-01) |
| `IDADE` | Patient age (paired with `COD_IDADE`) | Filter `0–17` and map 5 age strata | Integer value interpreted via `COD_IDADE`: `'2'`=days (`0..30` → `< 1 year`), `'3'`=months (`1..11` → `< 1 year`), `'4'`=years (`1..99`), `'5'`=100+ years (`100 + IDADE`) | Verified (pilot 2024-01) |
| `DT_INTER` | Hospital admission date | Temporal filtering & `DT_INTER <= DT_SAIDA` check | `YYYYMMDD` string (includes admissions prior to billing competency `2024-01`) | Verified (pilot 2024-01) |
| `DT_SAIDA` | Hospital discharge date | Consistency validation with `DT_INTER` | `YYYYMMDD` string | Verified (pilot 2024-01) |
| `DIAS_PERM` | Length of stay (days) | Analyze only if available and consistent | Integer (`0+` days) | Verified (pilot 2024-01) |
| `VAL_TOT` | Total AIH value (BRL) | Analyze only if available and consistent | Float (`0.0+` BRL) | Verified (pilot 2024-01) |
| `IDENT` | AIH type identifier | Separate initial/normal AIH vs. continuation AIH | String `'1'` (AIH Normal: 121,572 MG / 2,803 MOC) and `'5'` (Long-stay continuation: 571 MG / 0 MOC) | Verified (pilot 2024-01) |

## Derived Analytical Columns (Generated in `src/transform_clean.py`)

| Derived Column | Source Column(s) | Transformation Purpose |
| --- | --- | --- |
| `ANO_INTER` | `DT_INTER` | Admission year for annual series analysis (`2015–2025`, noting 2025 coverage) |
| `IDADE_ANOS` | `IDADE` (+ unit/code rule) | Standardized age in completed years (`0` to `17`, `< 1` mapped to `0`) |
| `FAIXA_ETARIA` | `IDADE_ANOS` | 5 standardized strata: `< 1 year`, `1–4`, `5–9`, `10–14`, `15–17` |
| `GRUPO_CID10` | `DIAG_PRINC` | Target diagnostic category verified against official ICD-10 tables |
| `TIPO_AIH` | `IDENT` | Explicit flag separating initial/normal AIH from continuation AIH |
