# Data Dictionary — SIH/SUS Hospital Admission Fields

> **Validation Rule:** Do not assume all 10 fields are available in every export format (e.g., summarized TabNet views vs. SIH/SUS `RD` microdata). Confirm each field's presence, data type, and encoding during the **Pre-Extraction** and **Week 1 Pilot Extraction** phases.

| Field | Expected Description | Expected Role in Pipeline | Observed Format / Encoding (Pilot) | Validation Status |
| --- | --- | --- | --- | --- |
| `MUNIC_RES` | Municipality of residence | Primary geographic filter (Montes Claros/MG) | *TBD (check 6-digit vs. 7-digit IBGE)* | Pending pilot |
| `MUNIC_MOV` | Municipality of hospitalization | Optional supplementary analysis only | *TBD* | Pending pilot |
| `DIAG_PRINC` | Principal diagnosis (ICD-10) | Diagnostic classification & grouping | *TBD* | Pending pilot |
| `SEXO` | Patient sex | Demographic stratification | *TBD (check numeric/string codes)* | Pending pilot |
| `IDADE` | Patient age | Filter `0–17` and map 5 age strata | *TBD (check `< 1 year` days/months encoding)* | Pending pilot |
| `DT_INTER` | Hospital admission date | Temporal filtering & `DT_INTER <= DT_SAIDA` check | *TBD (check `YYYYMMDD` vs. `DD/MM/YYYY`)* | Pending pilot |
| `DT_SAIDA` | Hospital discharge date | Consistency validation with `DT_INTER` | *TBD* | Pending pilot |
| `DIAS_PERM` | Length of stay (days) | Analyze only if available and consistent | *TBD* | Pending pilot |
| `VAL_TOT` | Total AIH value (BRL) | Analyze only if available and consistent | *TBD* | Pending pilot |
| `IDENT` | AIH type identifier | Separate initial/normal AIH vs. continuation AIH | *TBD (verify official SIH/SUS dictionary)* | Pending pilot |

## Derived Analytical Columns (Generated in `src/transform_clean.py`)

| Derived Column | Source Column(s) | Transformation Purpose |
| --- | --- | --- |
| `ANO_INTER` | `DT_INTER` | Admission year for annual series analysis (`2015–2025`, noting 2025 coverage) |
| `IDADE_ANOS` | `IDADE` (+ unit/code rule) | Standardized age in completed years (`0` to `17`, `< 1` mapped to `0`) |
| `FAIXA_ETARIA` | `IDADE_ANOS` | 5 standardized strata: `< 1 year`, `1–4`, `5–9`, `10–14`, `15–17` |
| `GRUPO_CID10` | `DIAG_PRINC` | Target diagnostic category verified against official ICD-10 tables |
| `TIPO_AIH` | `IDENT` | Explicit flag separating initial/normal AIH from continuation AIH |
