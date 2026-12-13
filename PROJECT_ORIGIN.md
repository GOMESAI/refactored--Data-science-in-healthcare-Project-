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
6. **v3.0 — Quantum Research Workspace, Hierarchical Directory, Global Search & Scroll Architecture (`2026-12-13`):**  
   Replaced the competing sequential navigation bars with a unified GitHub-Settings-style 5-folder hierarchical directory (`01. Project Overview` through `05. Execution & Audit`, including nested `Weekly Records W1–W4`), dynamic clickable breadcrumbs, `#hash` navigation memory, zero-dependency bilingual global search (`Ctrl+K` / `/`), translucent horizontal scroll edge indicators, natural vertical document scrolling with collapsible README chapters, a compact topbar with consolidated `Tools ▾` dropdown, mobile slide-in drawer (`375×812`..`1440×900`), and vivid color-coded analytical visualizations backed by `51` automated Pytest checks.
7. **v3.1 — Clinical-Age Plausibility Audit, Secondary Surveillance & Interactive Research Filter (`2026-12-13`):**  
   Fixed all Harness-to-Analytics navigation shortcuts (`WS_NAV.navigateTo`), added non-destructive clinical-age plausibility sensitivity analysis (`115` raw vs. `114` plausible Cap. V; `<1y F328`, `3y X845`, `7y X789`) with LGPD-sanitized hybrid evidence trail (`docs/clinical_plausibility_audit_2024.md` + local-only CSV + CLI `audit-plausibility`), implemented bidirectional `X60–X84 × F00–F99` rechecking, `DIAGSEC1..9` completeness scorecard (`8.8%` overall, `0%` `DIAGSEC2..9`), independent `Y10–Y34` (`4`) and `T36–T50` (`14`) surveillance layers, an interactive multi-dimension research filter, and a 6th analytical chart.
