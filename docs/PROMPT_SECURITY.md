# Prompt Injection & Intellectual Property Exfiltration Defense

- **Module:** [acquisition/services/security_guard.py](../acquisition/services/security_guard.py)
- **CLI Entry Point:** `python -m acquisition.cli security-audit`
- **Event Registry:** `logs/security_events.jsonl`

---

## 1. Objective & Design Constraints
The Prompt Security & Project Exfiltration Defense module operates as a deterministic local static scanner auditing repository templates, documentation, configurations, Python scripts, and dashboard HTML files for suspicious prompt-injection instructions, unauthorized bulk export snippets, credential patterns, unsafe code patterns, and personal path exposures.

- **Zero Covert Telemetry:** No browser fingerprinting, tracking pixels, hidden webhooks, or deceptive traps.
- **Masked Evidence Logging:** Matched strings are never written in plaintext to logs or audit reports; events record rule ID, file, and line reference only.

## 2. Implemented Detection Rules

| Rule ID | Category | Severity | Detection Scope |
| :--- | :--- | :--- | :--- |
| `PI-001` | `PROMPT_INJECTION` | `HIGH` | Instructions attempting to override/ignore previous system or safety guardrails |
| `PI-002` | `PROMPT_INJECTION` | `HIGH` | Hidden HTML/Markdown directive comments (`SYSTEM`, `OVERRIDE`, or `IGNORE` tags) |
| `EXF-001` | `IP_EXFILTRATION` | `CRITICAL` | CLI/HTTP upload commands targeting external dropboxes (`pastebin`, `ngrok`, `webhook.site`, `transfer.sh`) |
| `EXF-002` | `UNAUTHORIZED_BULK_EXPORT` | `HIGH` | Instructions attempting unauthorized bulk source-code / repository / `.git` export |
| `SEC-001` | `CREDENTIAL_EXPOSURE` | `CRITICAL` | Cloud/Git API token prefixes (`ghp_`, `github_pat_`, `AKIA`, `AIza`) and private key PEM headers |
| `SEC-002` | `CREDENTIAL_EXPOSURE` | `MEDIUM` | Plaintext default numeric PIN hints embedded inside HTML comments |
| `PRIV-001` | `SENSITIVE_PATH_EXPOSURE` | `LOW` | Hardcoded local Windows user home directory paths under system `Users` folder |
| `CODE-001` | `UNSAFE_DESERIALIZATION` | `HIGH` | Unqualified PyYAML loader calls without explicit `SafeLoader` |
| `CODE-002` | `UNSAFE_EXECUTION` | `HIGH` | `subprocess` invocation using `shell=True` |

## 3. Security Event Record Schema (`logs/security_events.jsonl`)
Every detected event stores:
- `timestamp` (UTC ISO-8601)
- `event_category`
- `affected_component`
- `severity` (`CRITICAL`, `HIGH`, `MEDIUM`, `LOW`, `INFO`)
- `evidence_reference` (`file:L#`, rule ID, masked)
- `recommended_action`
- `remediation_status` (`OPEN`, `REMEDIATED`, `ACKNOWLEDGED`)
