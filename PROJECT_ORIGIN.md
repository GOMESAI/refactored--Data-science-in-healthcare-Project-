# Project Origin & Architectural Evolution

- **Project Creator & Owner:** Gabriel Gomes da Silva
- **Geographic & Population Focus:** Residents aged `0–17` years in Montes Claros (MG), Brazil (`MUNIC_RES = "314330"`)
- **Primary Data Source:** Public Hospital Information System (`SIH/SUS` — Reduced AIH `RD*.dbc` microdata, `2015–2025`)

## Chronological Evolution

1. **v1.0 — Structured Study Roadmap & Research Delimitation:**  
   Initial 4-week milestone framework (`29` structured engineering milestones), methodological caution rules (`X60–X84` ≠ suicide attempts; `IDENT` continuity vs. unique patients), and relational SQL schema design.
2. **v1.5 / 2.0 — Extraction Harness, Real Pilot & Stage Reconciliation:**  
   Integration of the local Acquisition Manager (`acquisition/app.py`, `acquisition/cli.py`), controlled single-competency DATASUS pilot execution on `RDMG2401.dbc` (`122,143` raw → `2,803` resident MOC → `407` accepted pediatric `0–17` AIHs), balanced multi-stage reconciliation eliminating double-counting, and `DEMO` vs. `REAL` dashboard log isolation.
3. **v2.1 & v2.2 — Institutional Accessibility, Temporal Matrix, Responsiveness & A4 PDF:**  
   Added the bilingual *Apresentação do Projeto / Project Overview*, primary official `IT_SIHSUS_1603.pdf` citation for `IDENT` & `SEQ_AIH5`, the 132-competency `2015–2025` temporal coverage audit matrix, `10 Core + 3 Complementary` data dictionary clarity, smartphone card adaptation, and `@page A4` print rules.
4. **v2.3 & v2.4 — Epidemiological Expansion, 12-Month Cohort, Security Governance & IP Provenance:**  
   Added cross-tabulation of Chapter V (`F00–F99`) × normalized age, secondary diagnosis scanning (`DIAGSEC1..9` & associated fields), independent `X60–X84` Groups A/B/C analysis, validated `DIAS_PERM` duration analytics, 12-month `MG / 2024` annual cohort consolidation (`5,281` `0–17` AIHs, `115` Cap. V), defensive security/prompt-exfiltration guardrails (`security_guard.py`), Apache-2.0 governance, and cryptographic SHA-256 project integrity manifest (`PROJECT_INTEGRITY_MANIFEST.json`).
5. **v2.5 — Entry Cover, Dual Executive & Technical Journeys, RPG Codex Navigation & Data Quality Polish (`2026-12-13`):**  
   Transformed the entry point into a clean bilingual Cover presenting verified creator metadata (`Gabriel Gomes da Silva`), explicit pending conceptual origin tracking (never conflating the first Git commit date `2026-12-07` with project inception), `01 — Executive Analysis` (accessible 8-section journey with 6 standardized-denominator charts & guided Harness walkthrough), `02 — Technical Analysis` (full preserved workbench), RPG-inspired bottom journey navigation bar, mobile-first layout across `320px–1366px`, snapshot privacy sanitization removing raw `N_AIH` identifiers from public JSON, and Portuguese stratum typo remediation (`"15 a 17 anos"`).
