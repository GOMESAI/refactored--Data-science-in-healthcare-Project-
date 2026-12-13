# Auditoria de Plausibilidade Clínico-Etária / Clinical-Age Plausibility Audit (MG · 2024)

> **LGPD / Privacidade:** Este relatório versionado é **100% sanitizado** (sem `N_AIH`, sem dia de nascimento em `NASC`, sem `CEP` e sem `CPF_AUT`). Registros aceitos originais nunca são apagados silenciosamente: o impacto é reportado via análise de sensibilidade.
>
> **LGPD / Privacy Notice:** This versioned report is **strictly sanitized** (no `N_AIH`, no full birth day in `NASC`, no `CEP`, no `CPF_AUT`). Accepted records are never silently deleted; clinical anomalies are surfaced via sensitivity analysis.

## Resumo de Sensibilidade / Sensitivity Summary

| Indicador / Indicator | Bruto Aceito (Raw Accepted) | Clinicamente Plausível (Plausible) | Sinalizados (Anomalia / Revisão) |
| :--- | ---: | ---: | ---: |
| Capítulo V Primário (`F00–F99`) | 715 | 709 | 6 anomalia · 0 revisão |
| Episódios Depressivos (`F32–F33`) | 282 | 281 | 1 anomalia · 0 revisão |
| Lesões Autoprovocadas (`X60–X84`) | 28 | 11 (5 sem revisão 5–9a) | 17 anomalia · 6 revisão |

## Registros Sinalizados / Flagged Evidence Records

### <a id="alert-01"></a>ALERT-01 · `AGE_CLINICAL_ANOMALY` (`2017-01` · `T658`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG1701.dbc` · SHA-256 prefix: `17faff36ef99ffdf`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2017-01 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `2` (2.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2014-06` / `1` | `DIAG_PRINC` / Secundários | `T658` / `DIAGSEC1=X660` |
| `COBRANCA` / `CNES` | `11` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-02"></a>ALERT-02 · `AGE_CLINICAL_ANOMALY` (`2017-01` · `T658`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG1701.dbc` · SHA-256 prefix: `17faff36ef99ffdf`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2017-01 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `2` (2.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2014-09` / `3` | `DIAG_PRINC` / Secundários | `T658` / `DIAGSEC1=X660` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-03"></a>ALERT-03 · `AGE_CLINICAL_ANOMALY` (`2018-03` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG1803.dbc` · SHA-256 prefix: `56f2effa481f52a1`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2018-03 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2014-01` / `3` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-04"></a>ALERT-04 · `AGE_CLINICAL_ANOMALY` (`2019-04` · `F100`)

- **Regra / Rule:** `CPA_CAPV_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS.
- **Reason (EN):** Mood/depressive (F30–F39), substance (F10–F19), or psychotic (F20–F29) principal diagnosis recorded under 5 years of age — likely birth-year/DOB entry error or mother-infant record swap in SIH/SUS.
- **Arquivo Fonte / Source File:** `RDMG1904.dbc` · SHA-256 prefix: `75596d64c2dfb984`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2019-04 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `1` (1.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2017-02` / `3` | `DIAG_PRINC` / Secundários | `F100` / `Nenhum / None` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-05"></a>ALERT-05 · `AGE_REVIEW_REQUIRED` (`2019-06` · `T434`)

- **Regra / Rule:** `CPA_SELFHARM_5_TO_9` (Severidade / Severity: `MEDIUM`)
- **Motivo (PT-BR):** Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade.
- **Reason (EN):** Intentional self-harm code (X60–X84) recorded between 5 and 9 years — requires human clinical-epidemiological and vulnerability/coding review.
- **Arquivo Fonte / Source File:** `RDMG1906.dbc` · SHA-256 prefix: `725d5697ccb1087c`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2019-06 --flag AGE_REVIEW_REQUIRED`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `8` (8.0a · `5 to 9 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2010-06` / `3` | `DIAG_PRINC` / Secundários | `T434` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-06"></a>ALERT-06 · `AGE_CLINICAL_ANOMALY` (`2020-07` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2007.dbc` · SHA-256 prefix: `8f5e94c5b541f3aa`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2020-07 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `1` (1.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2018-10` / `1` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-07"></a>ALERT-07 · `AGE_CLINICAL_ANOMALY` (`2020-11` · `T470`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2011.dbc` · SHA-256 prefix: `8abf06f4e0ca7ae3`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2020-11 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `2` (2.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2018-01` / `3` | `DIAG_PRINC` / Secundários | `T470` / `DIAGSEC1=X630` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-08"></a>ALERT-08 · `AGE_CLINICAL_ANOMALY` (`2020-12` · `T441`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2012.dbc` · SHA-256 prefix: `bab62c484023bae2`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2020-12 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `2` (2.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `3`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2018-03` / `3` | `DIAG_PRINC` / Secundários | `T441` / `DIAGSEC1=X660` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-09"></a>ALERT-09 · `AGE_CLINICAL_ANOMALY` (`2021-01` · `T425`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2101.dbc` · SHA-256 prefix: `998fdfcfe4f0377a`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2021-01 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0301060010` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2016-12` / `1` | `DIAG_PRINC` / Secundários | `T425` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `11` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-10"></a>ALERT-10 · `AGE_REVIEW_REQUIRED` (`2021-05` · `T659`)

- **Regra / Rule:** `CPA_SELFHARM_5_TO_9` (Severidade / Severity: `MEDIUM`)
- **Motivo (PT-BR):** Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade.
- **Reason (EN):** Intentional self-harm code (X60–X84) recorded between 5 and 9 years — requires human clinical-epidemiological and vulnerability/coding review.
- **Arquivo Fonte / Source File:** `RDMG2105.dbc` · SHA-256 prefix: `5d9e89959af6d10d`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2021-05 --flag AGE_REVIEW_REQUIRED`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `6` (6.0a · `5 to 9 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2014-07` / `1` | `DIAG_PRINC` / Secundários | `T659` / `DIAGSEC1=X699` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-11"></a>ALERT-11 · `AGE_CLINICAL_ANOMALY` (`2021-07` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2107.dbc` · SHA-256 prefix: `68912c614fd3d96d`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2021-07 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2018-02` / `3` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-12"></a>ALERT-12 · `AGE_CLINICAL_ANOMALY` (`2021-08` · `T427`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2108.dbc` · SHA-256 prefix: `4a7191505bcb4870`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2021-08 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2018-03` / `3` | `DIAG_PRINC` / Secundários | `T427` / `DIAGSEC1=X649` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-13"></a>ALERT-13 · `AGE_CLINICAL_ANOMALY` (`2021-11` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2111.dbc` · SHA-256 prefix: `7283631e0a83f075`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2021-11 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0301060010` |
| `COD_IDADE` / `IDADE` | `4` / `2` (2.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2019-08` / `1` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-14"></a>ALERT-14 · `AGE_CLINICAL_ANOMALY` (`2022-06` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2206.dbc` · SHA-256 prefix: `03ac67440814aee3`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2022-06 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2019-01` / `1` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-15"></a>ALERT-15 · `AGE_REVIEW_REQUIRED` (`2022-06` · `T782`)

- **Regra / Rule:** `CPA_SELFHARM_5_TO_9` (Severidade / Severity: `MEDIUM`)
- **Motivo (PT-BR):** Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade.
- **Reason (EN):** Intentional self-harm code (X60–X84) recorded between 5 and 9 years — requires human clinical-epidemiological and vulnerability/coding review.
- **Arquivo Fonte / Source File:** `RDMG2206.dbc` · SHA-256 prefix: `03ac67440814aee3`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2022-06 --flag AGE_REVIEW_REQUIRED`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0303060050` |
| `COD_IDADE` / `IDADE` | `4` / `7` (7.0a · `5 to 9 years`) | `DIAS_PERM` / `IDENT` | `3`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2015-04` / `3` | `DIAG_PRINC` / Secundários | `T782` / `DIAGSEC1=X669` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-16"></a>ALERT-16 · `AGE_REVIEW_REQUIRED` (`2023-01` · `T542`)

- **Regra / Rule:** `CPA_SELFHARM_5_TO_9` (Severidade / Severity: `MEDIUM`)
- **Motivo (PT-BR):** Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade.
- **Reason (EN):** Intentional self-harm code (X60–X84) recorded between 5 and 9 years — requires human clinical-epidemiological and vulnerability/coding review.
- **Arquivo Fonte / Source File:** `RDMG2301.dbc` · SHA-256 prefix: `584a609cd41cba26`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2023-01 --flag AGE_REVIEW_REQUIRED`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308030036` |
| `COD_IDADE` / `IDADE` | `4` / `5` (5.0a · `5 to 9 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2017-09` / `1` | `DIAG_PRINC` / Secundários | `T542` / `DIAGSEC1=X698` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-17"></a>ALERT-17 · `AGE_CLINICAL_ANOMALY` (`2023-04` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2304.dbc` · SHA-256 prefix: `aa96717aeb5d840b`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2023-04 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `4` (4.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2018-04` / `1` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X641` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-18"></a>ALERT-18 · `AGE_CLINICAL_ANOMALY` (`2023-09` · `T181`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2309.dbc` · SHA-256 prefix: `7cbaeaa8c3e98a93`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2023-09 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308030010` |
| `COD_IDADE` / `IDADE` | `4` / `1` (1.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2022-08` / `3` | `DIAG_PRINC` / Secundários | `T181` / `DIAGSEC1=X788` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-19"></a>ALERT-19 · `AGE_CLINICAL_ANOMALY` (`2023-10` · `F181`)

- **Regra / Rule:** `CPA_CAPV_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS.
- **Reason (EN):** Mood/depressive (F30–F39), substance (F10–F19), or psychotic (F20–F29) principal diagnosis recorded under 5 years of age — likely birth-year/DOB entry error or mother-infant record swap in SIH/SUS.
- **Arquivo Fonte / Source File:** `RDMG2310.dbc` · SHA-256 prefix: `d3202ab286de7ae6`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2023-10 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `1` (1.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `0`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2022-08` / `1` | `DIAG_PRINC` / Secundários | `F181` / `Nenhum / None` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-20"></a>ALERT-20 · `AGE_CLINICAL_ANOMALY` (`2023-11` · `F190`)

- **Regra / Rule:** `CPA_CAPV_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS.
- **Reason (EN):** Mood/depressive (F30–F39), substance (F10–F19), or psychotic (F20–F29) principal diagnosis recorded under 5 years of age — likely birth-year/DOB entry error or mother-infant record swap in SIH/SUS.
- **Arquivo Fonte / Source File:** `RDMG2311.dbc` · SHA-256 prefix: `b96a38f0ebbc7640`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2023-11 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `2` (2.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2021-09` / `1` | `DIAG_PRINC` / Secundários | `F190` / `Nenhum / None` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-21"></a>ALERT-21 · `AGE_REVIEW_REQUIRED` (`2024-04` · `T192`)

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

### <a id="alert-22"></a>ALERT-22 · `AGE_CLINICAL_ANOMALY` (`2024-09` · `F328`)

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

### <a id="alert-23"></a>ALERT-23 · `AGE_CLINICAL_ANOMALY` (`2024-11` · `T16`)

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

### <a id="alert-24"></a>ALERT-24 · `AGE_CLINICAL_ANOMALY` (`2025-01` · `S090`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2501.dbc` · SHA-256 prefix: `aceea22322803640`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2025-01 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0303040084` |
| `COD_IDADE` / `IDADE` | `4` / `2` (2.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `3`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2022-10` / `1` | `DIAG_PRINC` / Secundários | `S090` / `DIAGSEC1=X649` |
| `COBRANCA` / `CNES` | `12` / `2149990` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-25"></a>ALERT-25 · `AGE_REVIEW_REQUIRED` (`2025-01` · `T424`)

- **Regra / Rule:** `CPA_SELFHARM_5_TO_9` (Severidade / Severity: `MEDIUM`)
- **Motivo (PT-BR):** Código X60–X84 registrado entre 5 e 9 anos — requer revisão humano-epidemiológica quanto a erro de codificação ou situação de vulnerabilidade.
- **Reason (EN):** Intentional self-harm code (X60–X84) recorded between 5 and 9 years — requires human clinical-epidemiological and vulnerability/coding review.
- **Arquivo Fonte / Source File:** `RDMG2501.dbc` · SHA-256 prefix: `aceea22322803640`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2025-01 --flag AGE_REVIEW_REQUIRED`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `5` (5.0a · `5 to 9 years`) | `DIAS_PERM` / `IDENT` | `3`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2019-01` / `3` | `DIAG_PRINC` / Secundários | `T424` / `DIAGSEC1=X610` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-26"></a>ALERT-26 · `AGE_CLINICAL_ANOMALY` (`2025-07` · `F130`)

- **Regra / Rule:** `CPA_CAPV_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS.
- **Reason (EN):** Mood/depressive (F30–F39), substance (F10–F19), or psychotic (F20–F29) principal diagnosis recorded under 5 years of age — likely birth-year/DOB entry error or mother-infant record swap in SIH/SUS.
- **Arquivo Fonte / Source File:** `RDMG2507.dbc` · SHA-256 prefix: `5e1e7b7a7eec7eae`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2025-07 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2022-05` / `3` | `DIAG_PRINC` / Secundários | `F130` / `Nenhum / None` |
| `COBRANCA` / `CNES` | `12` / `2149990` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-27"></a>ALERT-27 · `AGE_CLINICAL_ANOMALY` (`2025-10` · `F190`)

- **Regra / Rule:** `CPA_CAPV_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Diagnóstico principal de transtorno do humor/depressão (F30–F39), uso de substâncias (F10–F19) ou psicose (F20–F29) registrado em menor de 5 anos — provável erro de digitação do ano de nascimento ou troca de prontuário mãe/lactente no SIH/SUS.
- **Reason (EN):** Mood/depressive (F30–F39), substance (F10–F19), or psychotic (F20–F29) principal diagnosis recorded under 5 years of age — likely birth-year/DOB entry error or mother-infant record swap in SIH/SUS.
- **Arquivo Fonte / Source File:** `RDMG2510.dbc` · SHA-256 prefix: `b5279960732631eb`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2025-10 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `03` / `0308020030` |
| `COD_IDADE` / `IDADE` | `2` / `0` (0.0a · `< 1 year`) | `DIAS_PERM` / `IDENT` | `2`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2025-09` / `3` | `DIAG_PRINC` / Secundários | `F190` / `Nenhum / None` |
| `COBRANCA` / `CNES` | `12` / `7366108` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-28"></a>ALERT-28 · `AGE_CLINICAL_ANOMALY` (`2025-10` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2510.dbc` · SHA-256 prefix: `b5279960732631eb`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2025-10 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `1` (1.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2024-03` / `1` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |

### <a id="alert-29"></a>ALERT-29 · `AGE_CLINICAL_ANOMALY` (`2025-10` · `T509`)

- **Regra / Rule:** `CPA_SELFHARM_UNDER5` (Severidade / Severity: `HIGH`)
- **Motivo (PT-BR):** Causa externa de lesão autoprovocada (X60–X84) registrada em menor de 5 anos — clinicamente implausível como autolesão intencional; provável erro de codificação de acidente infantil.
- **Reason (EN):** Intentional self-harm external-cause code (X60–X84) recorded under 5 years of age — clinically implausible as intentional self-harm; likely coding error for pediatric accident.
- **Arquivo Fonte / Source File:** `RDMG2510.dbc` · SHA-256 prefix: `b5279960732631eb`
- **Inspeção Local (CLI):** `python -m acquisition.cli audit-plausibility --competency 2025-10 --flag AGE_CLINICAL_ANOMALY`

| Campo / Field | Valor Sanitizado / Sanitized Value | Campo / Field | Valor Sanitizado / Sanitized Value |
| :--- | :--- | :--- | :--- |
| `MUNIC_RES` / `MUNIC_MOV` | `314330` / `314330` | `ESPEC` / `PROC_REA` | `07` / `0308020030` |
| `COD_IDADE` / `IDADE` | `4` / `3` (3.0a · `1 to 4 years`) | `DIAS_PERM` / `IDENT` | `1`d / `1` |
| `NASC` (mascarado) / `SEXO` | `2021-11` / `1` | `DIAG_PRINC` / Secundários | `T509` / `DIAGSEC1=X640` |
| `COBRANCA` / `CNES` | `12` / `2219654` | Privacidade / Privacy | `N_AIH`, dia `NASC`, `CEP` omitidos |
