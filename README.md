# Health Data Science & Engineering Applied Project (SIH/SUS)

[![Live Interactive Panel](https://img.shields.io/badge/Live_Panel-GitHub_Pages-2563eb?style=for-the-badge&logo=github)](https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/)
[![Stack](https://img.shields.io/badge/Stack-Python_%7C_Pandas_%7C_SQL_%7C_Power_BI-16a34a?style=for-the-badge)](#)
[![Data Source](https://img.shields.io/badge/Source-DATASUS_SIH%2FSUS-0f172a?style=for-the-badge)](#)
[![Status](https://img.shields.io/badge/Status-Planning_%26_Pre--Extraction-f59e0b?style=for-the-badge)](#)

> **Interactive Study & Project Dashboard:** [**Open the Live Bilingual Panel (EN / PT-BR)**](https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/)
> Track the 4-week roadmap, audit the 10 SIH/SUS fields, monitor the **7 reproducibility artifacts**, log incremental progress, and export JSON/Markdown backups directly from the browser.

---

## 1. Purpose and Technical Architecture

- **Purpose:** Transform public healthcare data into clear, reproducible, and actionable insights for hospital management and public health, combining practical healthcare experience with **Python, Pandas, SQL, automated data quality testing, and Power BI**.
- **Current Status:** Reproducible engineering skeleton and planning documentation ready. No real DATASUS numbers or rates have been extracted yet; all quantitative results depend on official dictionary verification and pilot extraction.

### 5-Layer Architecture

```text
  [1] DATASUS / SIH-SUS (Public Healthcare Source)
               │
               ▼
  [2] Python + Pandas (src/ — Extraction, Cleaning, Validation & Rules)
               │
               ▼
  [3] SQL (sql/ — Relational Modeling, Queries & Epidemiological Metrics)
               │
               ▼
  [4] Power BI (Interactive Dashboard, Filters & Analytical Visuals)
               │
               ▼
  [5] Technical Report & Reproducibility (tests/, docs/, config/ & Limitations)
```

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
├── requirements.txt                  # Python dependencies
├── .gitignore                        # Excludes raw heavy data & caches
├── .nojekyll                         # Clean GitHub Pages static hosting
├── config/
│   └── project_config.yaml           # Scope, age strata & ICD-10 configuration
├── docs/
│   ├── data_dictionary.md            # 10 SIH/SUS fields + derived columns
│   └── transformation_rules.md       # Cleaning, quality & epidemiological rules
├── src/
│   ├── extract_pilot.py              # Pilot CSV inspector
│   ├── transform_clean.py            # Stage 1 Python + Pandas ETL pipeline
│   └── quality_checks.py             # Reusable data-quality checks
├── sql/
│   ├── schema.sql                    # Stage 2 relational schema
│   └── epidemiological_queries.sql   # Analytical SQL queries
├── tests/
│   └── test_data_quality.py          # Pytest data-quality verification suite
├── data/
│   ├── raw/                          # Place raw DATASUS downloads here (ignored by git)
│   └── processed/                    # Cleaned outputs (ignored by git)
├── cronograma.md                     # Detailed 4-week schedule
├── recursos.md                       # Official references & study tracks
└── anotacoes/                        # Weekly technical & daily logs
    ├── semana-01.md
    ├── semana-02.md
    ├── semana-03.md
    └── semana-04.md
```

### Quick Start (Reproduce Locally)

```bash
# 1. Create virtual environment and install dependencies
python -m venv .venv
source .venv/bin/activate   # On Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt

# 2. Run automated data-quality unit tests
pytest -v

# 3. Inspect a pilot CSV placed in data/raw/
python -m src.extract_pilot --input data/raw/piloto_sih.csv

# 4. Run Stage 1 cleaning & transformation pipeline
python -m src.transform_clean --input data/raw/piloto_sih.csv --output data/processed/sih_clean.csv
```
