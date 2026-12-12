# Security Changelog

## [v2.3.0] — 2026-12-12
### Added
- Defensive scanner & event registry (`acquisition/services/security_guard.py`, CLI `security-audit`, `logs/security_events.jsonl`).
- Reproducible SHA-256 artifact integrity generator (`PROJECT_INTEGRITY_MANIFEST.json`, CLI `build-manifest`) and provenance metadata ([PROJECT_METADATA.json](./PROJECT_METADATA.json)).
- Strict `<meta http-equiv="Content-Security-Policy">` header in `PAINEL_ESTUDOS.html` and `index.html`.
- Automated security regression tests (`tests/test_security.py`) covering prompt injection, secret detection, bulk exfiltration detection, SHA-256 manifest verification, and CSP/DOM hardening.

### Fixed / Remediated
- Removed literal local Windows home directory path from public [README.md](./README.md) CLI examples.
- Removed plaintext default temporary PIN numeric hint comment from `PAINEL_ESTUDOS.html` / `index.html`.
- Sanitized Streamlit uploaded filename using `Path(uploaded.name).name` in `acquisition/ui/local_interface.py`.
- Hardened `updateSaveBadge()` timestamp sanitization (`escapeHtml` / regex whitelist) and excluded untracked local backup `.zip`/Drive folders in `.gitignore`.

## [v2.2.0] — 2026-12-10
- Preserved Mode 3 two-factor lock (`full_extraction_enabled: false` + confirmation phrase) and added local log structure validation (`validateImportedHarnessPayload()`).
