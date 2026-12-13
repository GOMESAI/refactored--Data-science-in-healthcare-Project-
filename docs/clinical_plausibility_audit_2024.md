# Auditoria de Plausibilidade Clínico-Etária / Clinical-Age Plausibility Audit (MG · 2024)

> **LGPD / Privacidade:** Este relatório versionado é **100% sanitizado** (sem `N_AIH`, sem dia de nascimento em `NASC`, sem `CEP` e sem `CPF_AUT`). Registros aceitos originais nunca são apagados silenciosamente: o impacto é reportado via análise de sensibilidade.
>
> **LGPD / Privacy Notice:** This versioned report is **strictly sanitized** (no `N_AIH`, no full birth day in `NASC`, no `CEP`, no `CPF_AUT`). Accepted records are never silently deleted; clinical anomalies are surfaced via sensitivity analysis.

## Resumo de Sensibilidade / Sensitivity Summary

| Indicador / Indicator | Bruto Aceito (Raw Accepted) | Clinicamente Plausível (Plausible) | Sinalizados (Anomalia / Revisão) |
| :--- | ---: | ---: | ---: |
| Capítulo V Primário (`F00–F99`) | 115 | 114 | 1 anomalia · 0 revisão |
| Episódios Depressivos (`F32–F33`) | 55 | 54 | 1 anomalia · 0 revisão |
| Lesões Autoprovocadas (`X60–X84`) | 3 | 2 (1 sem revisão 5–9a) | 1 anomalia · 1 revisão |

## Registros Sinalizados / Flagged Evidence Records

### <a id="alert-01"></a>ALERT-01 · `AGE_REVIEW_REQUIRED` (`2024-04` · `T192`)

- **Regra / Rule:** `CPA_SELFHARM_5_TO_9` (Severidade / Severity: `MEDIUM`)
- **Motivo (PT-BR):** Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade.
- **Reason (EN):** Intentional self-harm code (X60–X84) recorded between 5 and 9 years — requires human clinical-epidemiological and vulnerability/coding review.
- **Arquivo Fonte / Source File:** `RDMG2404.dbc` · SHA-256 prefix: `56c2cfa3c4f1c7b5`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2024-04 --flag AGE_REVIEW_REQUIRED`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308030010` |
| `COD_IDADE` / `IDADE` | `4` / `7` (7.0a · `5 to 9 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2016-09` / `3` | `DIAG_PRINC` / Secundários | `T192` / `DIAGSEC1=X789` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-02"></a>ALERT-02 · `AGE_CLINICAL_ANOMALY` (`2024-09` · `F328`)

- **Regra / Rule:** `CPA_CAPV_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS.
- **Reason (EN):** Mood/depressive (F30–F39), substance (F10–F19), or psychotic (F20–F29) principal diagnosis recorded under 5 years of age — likely birth-year/DOB entry error or mother-infant record swap in SIH/SUS.
- **Arquivo Fonte / Source File:** `RDMG2409.dbc` · SHA-256 prefix: `badb4e6d1092883f`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2024-09 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `87` / `0303170131` |
| `COD_IDADE` / `IDADE` | `3` / `3` (0.0a · `< 1 year`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2024-05` / `3` | `DIAG_PRINC` / Secundários | `F328` / `Nenhum / None` |
| `COBRANCA` / `CNES` | `12` / `2219638` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-03"></a>ALERT-03 · `AGE_CLINICAL_ANOMALY` (`2024-11` · `T16`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2411.dbc` · SHA-256 prefix: `2341875237369ab5`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2024-11 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `01` / `0404010318` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `0`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2021-01` / `1` | `DIAG_PRINC` / Secundários | `T16` / `DIAGSEC1=X845` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |
