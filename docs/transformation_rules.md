# Transformation, Exclusion Audit & Data Quality Rules

> **Rules Version:** `2024.1-pilot-verified` (`ETL_VERSION = "1.1.0"`)  
> **Reconciled Pilot Reference:** `RDMG2401.dbc` (`MG / 2024-01`) · Raw = `122,143` → MOC = `2,803` → Validated `0–17` = `407` (`reconciliation_balanced = True`).

---

## 1. Ingestion & Raw Preservation (`src/extract_pilot.py`)
1. Keep original `.dbc` files untouched inside `data/raw/sihsus/` with SHA-256 provenance (`.meta.json`).
2. Decompress inside an ASCII-safe temporary directory (`pyreaddbc`) before reading into Pandas.
3. Verify presence of mandatory core columns (`MUNIC_RES`, `DIAG_PRINC`, `SEXO`, `IDADE`, `DT_INTER`, `DT_SAIDA`, `IDENT`) and supplementary columns (`MUNIC_MOV`, `DIAS_PERM`, `VAL_TOT`).

## 2. Sequential Filtering & Exclusion Categories A–E (`src/transform_clean.py`)

Every record is evaluated against all quality rules simultaneously so `*_rejected.csv` records **all** failing criteria (`ALL_REJECTION_REASONS`, `REJECTION_RULE_COUNT`) without ever double-counting unique rows across totals:

| Category | Stage Code | Applied Rule | Pilot Result (`RDMG2401.dbc`) |
| --- | --- | --- | --- |
| **A. Geographic exclusions** | `STAGE_1_GEOGRAPHY` | `MUNIC_RES != "314330"` (Montes Claros/MG; `MUNIC_MOV` retained supplementary only) | `119,340` unique rows (`122,143 - 119,340 = 2,803` MOC) |
| **B. Age exclusions** | `STAGE_2_AGE` | `COD_IDADE` + `IDADE` outside `0 <= IDADE_ANOS <= 17` or missing/unparseable (`2`=days, `3`=months, `4`=years, `5`=100+) | `2,396` target MOC rows (`2,803 - 2,396 = 407`; `107,459` total rule events across MG) |
| **C. Temporal date rejections** | `STAGE_3_DATES` | Missing/unparseable `DT_INTER`/`DT_SAIDA` OR `DT_SAIDA < DT_INTER` | `0` across all `122,143` MG rows and `0` in MOC (verified directly) |
| **D. Data integrity / core quality rejections** | `STAGE_4_DATA_QUALITY` | Blank/null core `DIAG_PRINC` or `IDENT` (within target territory & age scope) | `0` across all `122,143` MG rows (`0` nulls/blanks verified) |
| **E. Other methodological rejections** | `STAGE_5_METHODOLOGICAL` | Explicit future exclusion rules if enabled (none active in baseline pilot) | `0` |

**Mathematical Reconciliation Equations (verified automatically):**
- `122,143 - 119,340 = 2,803` (Stage 1: MG → Montes Claros residents)
- `2,803 - 2,396 = 407` (Stage 2+3+4: Montes Claros residents → Validated `0–17`)
- `2,396 + 119,340 = 121,736` (Unique all-stage rejected rows across MG)

## 3. Mutually Exclusive Primary ICD-10 Classification (`DIAG_PRINC`)
Longest-prefix precedence guarantees every validated record maps to **at most one** primary group:
1. **Depressive episodes:** `F32–F33` (`depressive_episodes`)
2. **Other mood disorders:** `F30`, `F31`, `F34`, `F38`, `F39` (`mood_disorders`, excluding `F32–F33`)
3. **Other Chapter V disorders:** `F00–F99` excluding `F30–F39` (`mental_behavioral_disorders`)
4. **Intentional self-harm:** `X60–X84` (`intentional_self_harm`)
5. **Other pediatric hospitalizations:** all remaining `DIAG_PRINC` codes (`other_or_unmapped`)

Secondary diagnoses (`DIAGSEC1..DIAGSEC9`, `TPDISEC1..9`) are documented separately (`DIAG_SECUN` is zero-filled from `201501` onwards per `IT_SIHSUS_1603.pdf`).

## 4. Mandatory Epidemiological & Governance Guardrails
- **Intentional self-harm ≠ Suicide attempts:** never assume automatic equivalence.
- **Hospitalization units vs. people:** SIH/SUS lacks a persistent longitudinal person ID; distinguish **AIH billing records (`N_AIH` + `IDENT`)**, **hospitalization episodes**, and **unique patients**. Never calculate individual readmission rates without authorized linkage.
- **Official `IDENT` validation status:** `IT_SIHSUS_1603.pdf` verifies `IDENT` (*Identificação do tipo da AIH*) and `SEQ_AIH5` (*Sequencial de longa permanência (AIH tipo 5)*); complete numeric code domain confirmation remains pending verification against the full *Manual Técnico Operacional do SIH/SUS*.
- **Temporal coverage (`2015–2025`) & Mode 3:** Coverage is tracked competency-by-competency in `docs/temporal_coverage_report.md` (`132/132` validated across `MG / 2015-01..2025-12`; historical pilot baseline `MG / 2024-01` preserved in `docs/pilot_extraction_report.md`). **Mode 3 remains CLI-gated (`--confirm AUTHORIZE_FULL_2015_2025`).**
