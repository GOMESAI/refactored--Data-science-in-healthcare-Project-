# Transformation & Data Quality Rules

> **Status:** Planning specification aligned with Stage 1 (**Data Engineering / Data Quality**) and Stage 2 (**Data Modeling & SQL**). Exact code mappings (`MUNIC_RES` IBGE code, `< 1 year` `IDADE` encoding, `IDENT` codes, and ICD-10 prefixes) must be finalized after checking official DATASUS documentation and running the pilot extraction.

---

## 1. Ingestion & Scope Rules (`src/extract_pilot.py`)
1. Preserve raw DATASUS files unmodified inside `data/raw/`.
2. Verify presence of all 10 expected columns (`MUNIC_RES`, `MUNIC_MOV`, `DIAG_PRINC`, `SEXO`, `IDADE`, `DT_INTER`, `DT_SAIDA`, `DIAS_PERM`, `VAL_TOT`, `IDENT`).
3. Confirm care scope is **exclusively hospital admissions** (no outpatient emergency visits without admission).

## 2. Cleaning & Standardization Rules (`src/transform_clean.py`)
1. **Geographic filter:** Keep records where `MUNIC_RES` matches the validated Montes Claros (MG) IBGE code (`MUNIC_MOV` kept separately only for supplementary analysis).
2. **Age standardization & filter (`0–17` years):**
   - Normalize `IDADE` according to the verified SIH/SUS unit/coding rule for `< 1 year` (days/months vs. years).
   - Exclude records outside `0 <= IDADE_ANOS <= 17` and log excluded row count.
   - Assign the 5 age strata:
     - `< 1 year`
     - `1 to 4 years`
     - `5 to 9 years`
     - `10 to 14 years`
     - `15 to 17 years`
3. **Date parsing & consistency:**
   - Parse `DT_INTER` and `DT_SAIDA` into ISO dates (`YYYY-MM-DD`).
   - Flag or exclude records with invalid dates or `DT_SAIDA < DT_INTER`, documenting every exclusion.
4. **ICD-10 grouping:**
   - Standardize `DIAG_PRINC` (uppercase, trimmed) and classify into the 4 verified target groups:
     - Mental and behavioral disorders
     - Mood disorders
     - Depressive episodes
     - Intentional self-harm
5. **AIH continuity (`IDENT`) & duplicate audit:**
   - Do **not** blindly drop rows without inspecting `IDENT`.
   - Flag continuation AIHs separately from initial/normal AIHs so downstream SQL and Power BI metrics never conflate **AIHs**, **admissions**, and **unique patients**.

## 3. Mandatory Epidemiological Guardrails
- **Intentional self-harm ≠ Suicide attempts:** Never automatically equate the two; document this distinction in the Power BI notes and technical report.
- **Readmissions limitation:** Public SIH/SUS data does not contain a stable individual patient ID. Never assert that two records belong to the same person or compute individual readmission rates.
- **2025 coverage:** Confirm monthly consolidation status in DATASUS before including 2025 in full-year trend comparisons.
