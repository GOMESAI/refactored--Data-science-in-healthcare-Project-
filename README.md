# Health Data Science Applied Project (SIH/SUS)

[![Live Interactive Panel](https://img.shields.io/badge/Live_Panel-GitHub_Pages-2563eb?style=for-the-badge&logo=github)](https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/)
[![Bilingual](https://img.shields.io/badge/Interface-EN_%7C_PT--BR-16a34a?style=for-the-badge)](#)
[![Data Source](https://img.shields.io/badge/Source-DATASUS_SIH%2FSUS-0f172a?style=for-the-badge)](#)
[![Status](https://img.shields.io/badge/Status-Planning_%26_Pre--Extraction-f59e0b?style=for-the-badge)](#)

> **Interactive Study & Project Dashboard:** [**Open the Live Bilingual Panel (EN / PT-BR)**](https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/)
> Use the web panel to track the 4-week roadmap, audit the 10 SIH/SUS fields, log incremental study entries, enforce epidemiological rigor checks, and export/import JSON progress backups or Markdown notebooks.

---

## 1. Purpose and Current Focus

- **Purpose:** Transform public healthcare data into clear, actionable insights for hospital management and public health, combining practical healthcare experience with software logic and AI training (Java & Artificial Intelligence certification track).
- **Current Focus:** Apply public data extraction, spreadsheet organization (Excel), descriptive epidemiological analysis, and dashboard visualization (Power BI) to a real, public, and methodologically rigorous healthcare project.
- **Project Status:** Documentation and study architecture in the planning phase. No numbers, rates, or clinical outcomes have been extracted yet; all quantitative findings depend on the pilot extraction and technical verification of SIH/SUS files.

---

## 2. Project Identity and Scope

- **Topic:** Epidemiological analysis of hospital admissions for mental and behavioral disorders among children and adolescents in Montes Claros (MG, Brazil), with emphasis on depressive episodes and intentional self-harm.
- **General Objective:** Conduct an epidemiological analysis of hospital admissions of children and adolescents aged **0 to 17 years**, residing in **Montes Claros (MG)**, using public data from Brazil's **Unified Health System Hospital Information System (SIH/SUS)** to identify frequency, demographic profile, diagnoses, and temporal trends over the intended period **2015–2025**, subject to data availability and consistency.

| Dimension | Defined Criterion |
| --- | --- |
| **Place of residence** | Montes Claros (MG) via `MUNIC_RES` (primary criterion); `MUNIC_MOV` only for supplementary analysis |
| **Target population** | Children and adolescents aged **0 to 17 years** |
| **Age groups (5 strata)** | `< 1 year` · `1–4 years` · `5–9 years` · `10–14 years` · `15–17 years` |
| **Intended period** | **2015 to 2025** (*verify monthly consolidation of 2025 before treating it as a full year*) |
| **Primary source** | **SIH/SUS** via **DATASUS** (official technical documentation + TabNet / microdata) |
| **Care scope** | **Exclusively hospital admissions** (excluding outpatient emergency visits without admission) |
| **Diagnoses (ICD-10)** | Mental and behavioral disorders · Mood disorders · Depressive episodes · Intentional self-harm |

---

## 3. Unified 4-Week Roadmap (Strict Order)

| Stage | Primary Focus | Tools | Planned Deliverables & Milestones | Notebook |
| --- | --- | --- | --- | --- |
| **Pre-Extraction** | Official verification before downloading the series | DATASUS · ICD-10 | Confirm file format containing all 10 fields, IBGE code for Montes Claros, coding of `IDADE` and `IDENT`, ICD-10 codes, and 2025 coverage. | [recursos.md](./recursos.md) |
| **Week 1** | Delimitation and data extraction | SIH/SUS · TabNet / Microdata | Understand AIH workflow, validate `MUNIC_RES`, audit the 10 fields, and run a **pilot extraction** before consolidating the historical series. | [anotacoes/semana-01.md](./anotacoes/semana-01.md) |
| **Week 2** | Organization, cleaning, and transformation | Excel | Import data, standardize dates/variables, audit missing/duplicate records, filter ages 0–17, build the 5 age strata and ICD-10 groups, and document exclusions. | [anotacoes/semana-02.md](./anotacoes/semana-02.md) |
| **Week 3** | Descriptive epidemiological analysis | Excel | Annual frequency, profile by sex and age group, most frequent diagnoses, temporal evolution, `DIAS_PERM`/`VAL_TOT` (if consistent), and `IDENT` analysis. | [anotacoes/semana-03.md](./anotacoes/semana-03.md) |
| **Week 4** | Interactive dashboard and technical report | Power BI · Report | Build interactive dashboard, interpret results with epidemiological caution, and write complete report with a dedicated section on readmissions and limitations. | [anotacoes/semana-04.md](./anotacoes/semana-04.md) |

---

## 4. The 10 SIH/SUS Fields to Validate in the Pilot Extraction

> **Validation rule:** Do not assume that all fields are available in every table or format (e.g., summarized TabNet views vs. SIH/SUS microdata files). Verify in official technical documentation before consolidating the multi-year dataset.

| Field | Expected Description | Methodological Consideration |
| --- | --- | --- |
| `MUNIC_RES` | Municipality of residence | Primary geographic criterion (Montes Claros/MG — verify IBGE code format in DATASUS) |
| `MUNIC_MOV` | Municipality of hospitalization | Supplementary analysis only (never replace `MUNIC_RES`) |
| `DIAG_PRINC` | Principal diagnosis (ICD-10) | Verify exact official ICD-10 codes before extraction |
| `SEXO` | Patient sex | Standardize coding during Week 2 |
| `IDADE` | Age | Check encoding for infants `< 1 year` (days/months vs. years in SIH/SUS) |
| `DT_INTER` | Admission date | Validate date format and consistency |
| `DT_SAIDA` | Discharge date | Validate format and coherence with `DT_INTER` |
| `DIAS_PERM` | Length of stay (days) | Analyze only if available and consistent |
| `VAL_TOT` | Total AIH value | Analyze only if available and consistent |
| `IDENT` | AIH type identifier | Essential to distinguish initial/normal AIH from continuation AIH |

---

## 5. Practical Methodology & Epidemiological Rigor

### Suggested Session Split
1. **Official Documentation & Foundations (35%):** Read SIH/SUS technical dictionaries, ICD-10 tables, and Excel/Power BI study modules, documenting rules in your own words.
2. **Hands-On Execution (55%):** Run pilot extraction, traceable cleaning in Excel, pivot tables, or Power BI visuals without skipping validation checks.
3. **Rigor Audit & Logging (10%):** Apply the 6 methodological checks in the [Interactive Panel](https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/), log progress incrementally, and record decisions in the weekly notebook.

### Golden Rules (Anti-Bias & Anti-Extrapolation)
- **Intentional self-harm ≠ Suicide attempts:** Never assume automatic equivalence between the two; explain this distinction explicitly in the technical report.
- **Readmissions and SIH/SUS Limitations:** Public SIH/SUS files do not provide a stable individual patient identifier to track the same person over time:
  - **Do not claim** that distinct records belong to the same individual;
  - **Do not compute** individual readmission rates without secure, authorized record linkage;
  - **Clearly distinguish** number of admissions, number of AIHs, and number of unique patients;
  - **Inspect `IDENT`** to separate continuation AIHs from independent admissions;
  - **Document** this limitation in the report and highlight it as an opportunity for future research using authorized linked datasets.
- **2025 Coverage:** Verify directly in DATASUS whether 2025 is complete or partial before including it in annual trend comparisons.

---

## 6. Expected Final Deliverables

1. **Organized and documented dataset** (Excel), respecting the public, aggregated/de-identified nature of the records.
2. **Epidemiological Power BI dashboard** with interactive filters for year, sex, age group, diagnostic group, and `IDENT`.
3. **Complete technical report** (Introduction, Objective, Methodology, Results, Discussion, and Limitations, with conclusions strictly grounded in analyzed data).
4. **Dedicated report section** explaining why individual readmissions cannot be reliably tracked using public SIH/SUS data alone.

---

## 7. Repository Structure & GitHub Pages Setup

```text
.
├── index.html               # Live bilingual web dashboard (GitHub Pages entry point)
├── PAINEL_ESTUDOS.html      # Local mirror of the interactive dashboard
├── README.md                # Full project documentation (this file)
├── cronograma.md            # Detailed 4-week schedule and field verification guide
├── recursos.md              # Official sources (DATASUS, ICD-10) & study tracks
├── .nojekyll                # Ensures clean static hosting on GitHub Pages
└── anotacoes/               # Weekly technical & daily progress notebooks
    ├── semana-01.md
    ├── semana-02.md
    ├── semana-03.md
    └── semana-04.md
```

### How to Enable the Live Panel on GitHub
1. Push all files above (including `index.html`, `.nojekyll`, and `anotacoes/`) to the `main` branch.
2. Open **Settings → Pages** in this repository.
3. Under **Build and deployment**, set **Source** to `Deploy from a branch`, select **`main`** and **`/ (root)`**, and click **Save**.
4. Add `https://gomesai.github.io/refactored--Data-science-in-healthcare-Project-/` to the repository **About → Website** field.

### Keeping Progress Synced Across Sessions
- Changes made in the live web panel save automatically in your browser (`localStorage`).
- To persist updates in the repository or switch devices, click **Export JSON** inside the panel header (or **Copy Weekly Markdown** / **Export Full Report (.md)** in the Notebook tab) and commit the updated notes/backup when desired.
