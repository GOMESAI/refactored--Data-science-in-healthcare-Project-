## Summary / Resumo
<!-- Describe clearly what changed and why / Descreva o que foi alterado e o motivo -->

## Scope & Type of Change
- [ ] Data Acquisition / Extraction Harness (`acquisition/`)
- [ ] ETL, Analytics & Quality Rules (`src/`)
- [ ] SQL Schema / Views / Queries (`sql/`) & BI Semantic Layer (`bi/`)
- [ ] Bilingual Dashboard UI (`index.html`, `assets/`)
- [ ] Documentation, Governance & Security (`README.md`, `docs/`, `LICENSE`, manifests)

## Methodological & Governance Guardrails (Mandatory)
- [ ] **Mode 3 governance check (`2015–2025` full extraction):** `pilot_approved: true` and explicit `--confirm AUTHORIZE_FULL_2015_2025` verified when running Mode 3.
- [ ] **SIH/SUS Epistemological Rules preserved:** `MUNIC_RES = 314330` primary filter, AIH ≠ Admission ≠ Unique Patient, `X60–X84` never equated automatically to suicide attempts, `0`-day stays/outliers preserved.
- [ ] **Bilingual Parity (`EN` / `PT-BR`):** Dashboard labels, metrics, and docs remain consistent in both languages without altering DEMO vs. real `.jsonl`/`.json` separation.

## DevSecOps & Reproducibility Verification
- [ ] **No secrets, PII, raw `.dbc`/`.parquet`/`.csv` datasets, `.env`, or local temporary logs staged.**
- [ ] Automated test suite passing locally (`pytest -v`).
- [ ] Security & child privacy audits clean (`python -m acquisition.cli security-audit` and `audit_public_artifact_privacy == []`).
- [ ] Development Diary & Sync Protocol updated post-verification (`docs/AUTHOR_DEVELOPMENT_DIARY.md` / `.agent/rules/diary-sync-protocol.md`) with honest status and zero PII.
- [ ] Dashboard sync, auditable inventory & SHA-256 manifest updated (`sync-dashboard`, `build_auditable_inventory`, `build-manifest`).
