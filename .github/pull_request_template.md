## Summary / Resumo
<!-- Describe clearly what changed and why / Descreva o que foi alterado e o motivo -->

## Scope & Type of Change
- [ ] Data Acquisition / Extraction Harness (`acquisition/`)
- [ ] ETL, Analytics & Quality Rules (`src/`)
- [ ] SQL Schema / Queries (`sql/`)
- [ ] Bilingual Dashboard UI (`PAINEL_ESTUDOS.html` / `index.html`)
- [ ] Documentation, Governance & Security (`README.md`, `docs/`, `LICENSE`, manifests)

## Methodological & Governance Guardrails (Mandatory)
- [ ] **Mode 3 remains LOCKED (`2015–2025` full extraction):** `full_extraction_enabled: false` in `config/project_config.yaml` unless explicitly authorized after pilot sign-off.
- [ ] **SIH/SUS Epistemological Rules preserved:** `MUNIC_RES = 314330` primary filter, AIH ≠ Admission ≠ Unique Patient, `X60–X84` never equated automatically to suicide attempts, `0`-day stays/outliers preserved.
- [ ] **Bilingual Parity (`EN` / `PT-BR`):** Dashboard labels, metrics, and docs remain consistent in both languages without altering DEMO vs. real `.jsonl`/`.json` separation.

## DevSecOps & Reproducibility Verification
- [ ] **No secrets, PII, raw `.dbc`/`.parquet`/`.csv` datasets, `.env`, or local temporary logs staged.**
- [ ] Automated test suite passing locally (`pytest -v`).
- [ ] Security audit clean (`python -m acquisition.cli security-audit`).
- [ ] Dashboard sync & SHA-256 manifest updated if versioned artifacts changed (`sync-dashboard` & `build-manifest`).
