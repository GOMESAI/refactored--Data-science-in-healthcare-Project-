[README.md](https://github.com/user-attachments/files/35978603/README.md)
# refactored--Data-science-in-healthcare-Project-
Transforming public healthcare data (SIH/SUS) into actionable insights for hospital management, combining hands-on healthcare experience with Java, AI, Excel, and Power BI. Currently in the planning phase, pending pilot data extraction and technical verification.
# Study Plan & Applied Project: Health Data Analysis (SIH/SUS)

> **Interactive Viewer (Chrome):** Open the file [PAINEL_ESTUDOS.html](./PAINEL_ESTUDOS.html) directly in Google Chrome to track your 4-week progress, manage checklists (automatically saved in your browser), audit the 10 fields from the SIH/SUS (Hospital Information System/Unified Health System) dataset, and apply an epidemiological rigor framework.

---

## 1. Purpose and Current Focus

- **Purpose:** To transform public health data into clear, actionable insights for hospital management and public health, bridging my practical experience in the healthcare sector with the logical and technological perspective gained from my training in Java and Artificial Intelligence (currently in the final stages of certification through Itaú).
- **Current Focus:** Applying the fundamentals of public data extraction, spreadsheet organization (Excel), epidemiological analysis, and visualization (Power BI) to a real-world, public-interest project that adheres to strict methodological standards.
- **Project Status:** Documentation in the planning phase. No figures, rates, or results have been extracted yet; all analyses are contingent upon a pilot extraction and technical verification of the SIH/SUS files.

---

## 2. Project Identity and Scope

- **Topic:** Epidemiological analysis of hospital admissions for mental and behavioral disorders among children and adolescents in Montes Claros (MG), with a specific focus on depressive episodes and self-inflicted injuries. - **General Objective:** To conduct an epidemiological analysis of hospital admissions for children and adolescents aged **0 to 17 years** residing in **Montes Claros (MG)**, using public data from the **SUS Hospital Information System (SIH/SUS)**. The analysis aims to identify the frequency, demographic profile, diagnoses, and temporal trends of these records over the period from **2015 to 2025**, subject to data availability and consistency.

| Dimension | Defined Criterion |
| --- | --- |
| **Place of residence** | Montes Claros (MG) via `MUNIC_RES` (primary criterion); `MUNIC_MOV` used only for supplementary analysis |
| **Target population** | Children and adolescents aged **0 to 17 years** |
| **Age groups (5 strata)** | `< 1 year` · `1–4 years` · `5–9 years` · `10–14 years` · `15–17 years` |
| **Intended period** | **2015–2025** (*verify monthly coverage for 2025 before including the full year*) |
| **Primary source** | **SIH/SUS** via **DATASUS** (technical documentation + TabNet / microdata) |
| **Care scope** | **Hospital admissions only** (excludes emergency care that does not result in admission) |
| **Diagnoses (ICD-10)** | Mental and behavioral disorders · Mood disorders · Depressive episodes · Self-inflicted injuries |

---

## 3. Unified 4-Week Roadmap (Strict Order)

| Stage | Primary Focus | Tools | Deliverables and Milestones | Notebook |
| --- | --- | --- | --- | --- |
| **Pre-Extraction** | Official verification before downloading the dataset | DATASUS · ICD-10 | Confirm the format includes the 10 required fields, the IBGE code for Montes Claros, the encoding for `IDADE` (age) and `IDENT` (patient identifier), ICD-10 codes, and coverage for 2025. | [recursos.md](./recursos.md) |
| **Week 1** | Data delimitation and extraction | SIH/SUS · TabNet / Microdata | Understand the AIH (Hospital Authorization) workflow, validate `MUNIC_RES` (municipality of residence), check the 10 fields, and perform a **pilot extraction** before consolidating the full dataset. | [semana-01.md](./anotacoes/semana-01.md) |
| **Week 2** | Organization, cleaning, and processing | Excel | Import data, standardize dates/variables, audit for missing values ​​or duplicates, filter for the 0–17 age group, create 5 age brackets and ICD-10 groupings, and document any exclusions. | [semana-02.md](./anotacoes/semana-02.md) |
| **Week 3** | Epidemiological analysis | Excel | Annual frequency, profile by sex and age group, most frequent diagnoses, temporal trends, `DIAS_PERM` (length of stay) / `VAL_TOT` (total cost) — provided they are consistent — and analysis of `IDENT`. | [semana-03.md](./anotacoes/semana-03.md) |
| **Week 4** | Dashboard and technical report | Power BI · Report | Build an interactive dashboard, interpret results with caution, and draft a comprehensive report, including a dedicated section on readmissions and study limitations. | [semana-04.md](./anotacoes/semana-04.md) | ---

## 4. The 10 SIH/SUS Fields to Validate in the Pilot Extraction

> **Validation rule:** Do not assume that all fields will be available in every table or format (e.g., TabNet summary views vs. SIH/SUS microdata). Consult the official documentation before consolidating the dataset.

| Field | Expected Description | Methodological Consideration |
| --- | --- | --- |
| `MUNIC_RES` | Municipality of residence | Primary geographic criterion (Montes Claros/MG — verify the IBGE standard used in DATASUS) |
| `MUNIC_MOV` | Municipality of hospitalization | For potential supplementary analysis (do not use as a substitute for `MUNIC_RES`) |
| `DIAG_PRINC` | Principal diagnosis (ICD-10) | Verify official codes prior to extraction |
| `SEXO` | Patient's sex | Standardize coding during Week 2 |
| `IDADE` | Age |
