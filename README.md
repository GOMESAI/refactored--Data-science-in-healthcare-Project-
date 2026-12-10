# Health Data Science & Engineering Applied Project (SIH/SUS)

[![Live Interactive Panel](https://img.shields.io/badge/Live_Panel-GitHub_Pages-2563eb?style=for-the-badge&logo=github)](https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/)
[![Stack](https://img.shields.io/badge/Stack-Python_%7C_Pandas_%7C_SQL_%7C_Power_BI-16a34a?style=for-the-badge)](#)
[![Data Source](https://img.shields.io/badge/Source-DATASUS_SIH%2FSUS-0f172a?style=for-the-badge)](#)
[![Status](https://img.shields.io/badge/Status-Pilot_Approved_%C2%B7_Mode_3_Locked-16a34a?style=for-the-badge)](#)

> **Interactive Study & Project Dashboard:** [**Open the Live Bilingual Panel (EN / PT-BR)**](https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/)
> Explore the 4-week roadmap, test the **Interactive Harness Demo** tab, audit the 10 SIH/SUS fields, log progress, and export JSON/Markdown backups directly from the browser.

---

## 1. Purpose, Extraction Harness & Technical Architecture

- **Purpose:** Transform public healthcare data into clear, reproducible, and actionable insights for hospital management and public health, combining practical healthcare experience with **Python, Pandas, SQL, automated data quality testing, and Power BI**.
- **Current Status:** Real pilot competency **`MG / 2024-01` (`RDMG2401.dbc`)** extracted, validated (`PASSED`, `407` AIHs aged `0–17` in Montes Claros / `314330`), and approved after human review. **Mode 3 (full 2015–2025 series)** remains **locked** until explicit authorization.

### 5-Layer Architecture (with Integrated Extraction Harness)

```text
  [1] DATASUS / SIH-SUS (Official Public Source · .dbc microdata)
               │
               ▼
  [2] Extraction Harness — HEALTH DATA ACQUISITION MANAGER (acquisition/)
      • Local GUI (Streamlit) & PowerShell CLI sharing the same Python core
      • Mode 1: Manual .dbc import   • Mode 2: Controlled 1-competency pilot
      • Mode 3: Full 2015–2025 (LOCKED until approval)
      • SHA-256 duplicate/integrity guard + execution logs (logs/)
               │
               ▼
  [3] Python + Pandas ETL & Quality Validation (src/)
      • extract_pilot.py → transform_clean.py → validate_data.py
      • Reproducible rules (COD_IDADE, MUNIC_RES=314330, ICD-10, IDENT)
               │
               ▼
  [4] SQL & Power BI (sql/ + .pbix)
      • Relational schema, IDENT-aware queries, slicers & KPI visuals
               │
               ▼
  [5] Technical Report & Reproducibility (tests/, docs/, config/)
      • Automated pytest suite (20 tests), data dictionary & limitations
```

### What Is the Extraction Harness?

Think of the Python scripts (`src/`) as the **engine** that cleans and checks hospital data. The **Extraction Harness (`acquisition/`)** is the **cockpit and safety belt** around that engine — built so researchers, healthcare managers, and evaluators can operate the pipeline safely without manually editing code or risking data corruption:

1. **Pilot-first safety (no accidental bulk downloads):** Instead of downloading years of raw files blindly, it checks availability and processes **one authorized month at a time** (or lets you import a local `.dbc` file) and keeps full-period extraction (**Mode 3**) locked until you explicitly approve the pilot.
2. **Evidence integrity & zero overwrite:** Every `.dbc` file is checked for integrity (`pyreaddbc`), hashed with **SHA-256** to detect duplicates, and preserved untouched in `data/raw/sihsus/`.
3. **Traceable audit trail:** Every run automatically creates CSV/Parquet outputs, separates rejected rows (never silently discarded), updates `docs/pilot_extraction_report.md`, and logs an immutable execution record in `logs/execution_history.jsonl`.
4. **Two ways to operate (plus a live Web Demo):** Run locally via the **visual interface** (`streamlit run acquisition/app.py`) or **PowerShell terminal** (`python -m acquisition.cli`), or test the workflow safely in the **`⚙️ Harness (Demo)`** tab of the live web dashboard.

---

## 2. Project Identity and Scope

- **Topic:** Epidemiological analysis of hospital admissions for mental and behavioral disorders among children and adolescents in Montes Claros (MG, Brazil), emphasizing depressive episodes and intentional self-harm.
- **General Objective:** Analyze hospital admissions of residents aged **0 to 17 years** in **Montes Claros (MG)** using public **SIH/SUS (DATASUS)** data to identify frequency, demographic profile, diagnoses, and temporal evolution across **2015–2025**, conditioned on data availability and consistency.

| Dimension | Defined Criterion |
| --- | --- |
| **Place of residence** | Montes Claros (MG) via `MUNIC_RES` (primary); `MUNIC_MOV` supplementary only |
| **Target population** | Children and adolescents aged **0 to 17 years** |
| **Age groups (5 strata)** | `< 1 year` · `1–4 years` · `5–9 years` · `10–14 years` · `15–17 years` |
| **Intended period** | **2015 to 2025** (*verify monthly consolidation of 2025 before treating as full year*) |
| **Primary source** | **SIH/SUS** via **DATASUS** (official technical documentation + TabNet / `RD` microdata) |
| **Care scope** | **Exclusively hospital admissions** (excluding outpatient emergency visits without admission) |
| **Diagnoses (ICD-10)** | Mental & behavioral disorders · Mood disorders · Depressive episodes · Intentional self-harm |

---

## 3. Unified 4-Week Roadmap & Engineering Stages

| Stage / Week | Engineering Focus | Stack | Key Deliverables & Milestones | Files |
| --- | --- | --- | --- | --- |
| **Pre-Extraction** | Official verification & environment setup | DATASUS · Python · YAML | Confirm format with all 10 fields, Montes Claros IBGE code, `IDADE`/`IDENT` rules, ICD-10 codes, 2025 coverage, and `config/project_config.yaml`. | [recursos.md](./recursos.md) |
| **Week 1** | Delimitation & pilot extraction | SIH/SUS · Python | Understand AIH workflow, validate `MUNIC_RES`, audit the 10 fields in `docs/data_dictionary.md`, and run `src/extract_pilot.py`. | [semana-01.md](./anotacoes/semana-01.md) |
| **Week 2 · Stage 1** | **Data Engineering / Data Quality** *(Top Priority)* | Python · Pandas · Pytest | Implement ingestion, cleaning, 0–17 filter, 5 age strata, ICD-10 grouping in `src/transform_clean.py`, rules in `docs/transformation_rules.md`, and quality tests. | [semana-02.md](./anotacoes/semana-02.md) |
| **Week 3 · Stage 2** | **Data Modeling & SQL Analysis** | SQL | Design relational tables in `sql/schema.sql`, write analytical queries in `sql/epidemiological_queries.sql`, and audit `DIAS_PERM`, `VAL_TOT`, and `IDENT`. | [semana-03.md](./anotacoes/semana-03.md) |
| **Week 4 · Stages 3 & 4** | **Business Intelligence, Reproducibility & Report** | Power BI · Pytest · Report | Build interactive Power BI dashboard, finalize 7 reproducibility checks, and write technical report with dedicated readmissions & limitations section. | [semana-04.md](./anotacoes/semana-04.md) |

---

## 4. The 10 SIH/SUS Fields to Validate in the Pilot Extraction

> Full dictionary template maintained in [docs/data_dictionary.md](./docs/data_dictionary.md). Do not assume all fields exist in every DATASUS format prior to pilot inspection.

| Field | Expected Description | Methodological Consideration |
| --- | --- | --- |
| `MUNIC_RES` | Municipality of residence | Primary geographic criterion (Montes Claros/MG — verify IBGE code format in DATASUS) |
| `MUNIC_MOV` | Municipality of hospitalization | Supplementary analysis only (never replace `MUNIC_RES`) |
| `DIAG_PRINC` | Principal diagnosis (ICD-10) | Verify exact official ICD-10 codes before extraction |
| `SEXO` | Patient sex | Standardize coding in `src/transform_clean.py` |
| `IDADE` | Age | Check encoding for infants `< 1 year` (days/months vs. years in SIH/SUS) |
| `DT_INTER` | Admission date | Validate ISO parsing and consistency |
| `DT_SAIDA` | Discharge date | Validate format and coherence (`DT_SAIDA >= DT_INTER`) |
| `DIAS_PERM` | Length of stay (days) | Analyze only if available and consistent |
| `VAL_TOT` | Total AIH value | Analyze only if available and consistent |
| `IDENT` | AIH type identifier | Essential to separate initial/normal AIHs from continuation AIHs |

---

## 5. Reproducibility & Epidemiological Rigor

### 7 Reproducibility Artifacts
1. **Data dictionary:** [docs/data_dictionary.md](./docs/data_dictionary.md)
2. **Transformation rules:** [docs/transformation_rules.md](./docs/transformation_rules.md)
3. **Configuration files:** [config/project_config.yaml](./config/project_config.yaml)
4. **Organized source & SQL code:** [src/](./src/) and [sql/](./sql/)
5. **Execution instructions:** documented below in Section 6
6. **Pinned dependencies:** [requirements.txt](./requirements.txt)
7. **Automated quality tests:** [tests/test_data_quality.py](./tests/test_data_quality.py)

### Golden Rules (Anti-Bias & Anti-Extrapolation)
- **Intentional self-harm ≠ Suicide attempts:** Never assume automatic equivalence; explain this distinction explicitly in Power BI notes and the technical report.
- **Readmissions & SIH/SUS Limitations:** Public SIH/SUS files lack a stable individual patient identifier:
  - **Do not claim** that distinct records belong to the same individual;
  - **Do not compute** individual readmission rates without authorized record linkage;
  - **Clearly distinguish** number of admissions, number of AIHs (`IDENT`), and unique patients;
  - **Document** this limitation as an opportunity for future linked-data studies.
- **2025 Coverage:** Confirm directly in DATASUS whether 2025 is complete or partial before plotting annual trends.

---

## 6. Execution Instructions & Repository Structure

```text
.
├── index.html                        # Live bilingual GitHub Pages dashboard
├── PAINEL_ESTUDOS.html               # Local mirror of the interactive dashboard
├── README.md                         # Project documentation (this file)
├── pyproject.toml                    # Pytest configuration
├── requirements.txt                  # Python dependencies
├── .gitignore                        # Excludes raw DBC, processed datasets & logs
├── .nojekyll                         # Clean GitHub Pages static hosting
├── acquisition/                      # HEALTH DATA ACQUISITION MANAGER (Harness)
│   ├── app.py                        # Local Streamlit GUI entry point
│   ├── cli.py                        # PowerShell / Terminal CLI entry point
│   ├── services/                     # Shared acquisition, integrity & file services
│   └── ui/                           # Streamlit interface components
├── config/
│   └── project_config.yaml           # Scope, acquisition, age strata & ICD-10 config
├── docs/
│   ├── data_dictionary.md            # 10 SIH/SUS fields + derived columns
│   ├── transformation_rules.md       # Cleaning, quality & epidemiological rules
│   ├── pilot_extraction_report.md    # Auto-generated pilot technical report
│   └── system_architecture.md        # Harness & pipeline system architecture
├── src/
│   ├── extract_pilot.py              # DBC/CSV reader & Parquet/CSV exporter
│   ├── transform_clean.py            # Stage 1 Python + Pandas ETL pipeline
│   ├── validate_data.py              # Errors vs. warnings validation module
│   └── quality_checks.py             # Reusable data-quality checks
├── sql/
│   ├── schema.sql                    # Stage 2 relational schema
│   └── epidemiological_queries.sql   # Analytical SQL queries
├── tests/
│   ├── test_acquisition.py           # Harness, duplicate & Mode 3 lock tests
│   ├── test_extraction.py            # DBC/CSV & Parquet export tests
│   ├── test_transformation.py        # Transformation & rejected-row tests
│   ├── test_validation.py            # Validation errors vs. warnings tests
│   └── test_data_quality.py          # Core quality checks suite
├── data/
│   ├── raw/sihsus/                   # Preserved original .dbc files (gitignored)
│   ├── processed/                    # Converted raw CSV/Parquet (gitignored)
│   └── validated/                    # Validated outputs & rejected trace (gitignored)
├── logs/                             # Structured JSONL execution history (gitignored)
├── cronograma.md                     # Detailed 4-week schedule
├── recursos.md                       # Official references & study tracks
└── anotacoes/                        # Weekly technical & daily logs
    ├── semana-01.md
    ├── semana-02.md
    ├── semana-03.md
    └── semana-04.md
```

### Quick Start (Reproduce Locally)

```powershell
# 1. Install dependencies and run automated test suite
pip install -r requirements.txt
pytest -v

# 2. Launch the local Graphical Extraction Harness (Streamlit)
streamlit run acquisition/app.py

# 3. Or run the shared Harness from PowerShell CLI
python -m acquisition.cli check-remote --uf MG --year 2024 --month 1
python -m acquisition.cli download-pilot --uf MG --year 2024 --month 1
python -m acquisition.cli run-pilot --file data/raw/sihsus/RDMG2401.dbc --competency 2024-01 --mode PILOT_DOWNLOAD
python -m acquisition.cli history
```
