# Auditoria de Redundância Executiva, Padrão 6 Perguntas & UX (`v4.1.0`)

**Objetivo (Eixo III & IV):** Eliminar duplicações textuais entre Capa, Visão Executiva, Gráficos e Workbench Técnico, padronizar cores semânticas estritas e prover sandbox operacional seguro do Extraction Harness.

---

## 1. Separação de Papéis por Superfície (De-duplicação Sistêmica)

| Superfície | Papel Único Após Refinamento `v4.1.0` | O Que Foi Removido / Evitado |
| :--- | :--- | :--- |
| **Capa (`cover`)** | Identidade oficial, autoria transparente (`age: null`), indicador de privacidade LGPD/ECA (`<5`), 4 KPIs de resumo e diretórios `01 Executiva` / `02 Técnica`. | Removidos blocos longos de explicação técnica repetida da stack SQL/BI. |
| **Resumo Executivo (`overview/executive-summary`)** | **Resumo Executivo em 6 Perguntas** (*O que é · Para que serve · Por que existe · Quem executa · Como funciona · Produto gerado*) + **4 Níveis de Divulgação Progressiva** (`<details>`). | Substituiu texto genérico corrido e corrigiu menção estática desatualizada (`3,816` → dinâmico `5,281` / `46,134`). |
| **Matriz Semântica CID-10 (`research/icd10`)** | Rota dedicada para os 11 blocos OMS (`F00–F99`), células protegidas `<5`, plausibilidade 4 faixas, investigação `F01`, coexistência e `IDENT`. | Desmembrada do clone de `renderChartsGalleryHtml` para eliminar duplicidade de tela com `research/charts`. |
| **Analítico Epidemiológico (`research/epidemiology`)** | Filtro + modo protegido LGPD/ECA, resumo agregado de regras (`rule_summary_public`), alertas Y10–Y34 / T36–T50 e nova **Seção 1.6 Semântica CID-10 & `F01`**. | Removidas notas de caso individual (`<1y` / `3y` / `nascYm` / `cnes` / `procRea`) da camada pública. |
| **Sandbox Operacional (`audit/harness-demo`)** | Preserva Modos `1–3` e adiciona **Seção 3: Sandbox em 9 Etapas com 4 Cenários Sintéticos** (`PASS_VALID`, `FAIL_CORRUPT_DBC`, `FAIL_DUP_SHA256`, `WARN_DATE_AGE`). | Rotulado explicitamente como **SIMULAÇÃO SINTÉTICA**, jamais confundido com dados reais de produção. |

---

## 2. Padrão Estrito de Cores Semânticas

* **Verde (`badge-success`):** Validado, compatível, aprovação integral, proteção ativa sem desvios.
* **Âmbar (`badge-warning`):** Atenção clínica/metodológica, classe `ATIPICO`, `INCONSISTENCIA_PROVAVEL` em revisão humana, ou trava preventiva ativa.
* **Vermelho (`badge-rose` / `badge-danger`):** Reservado **exclusivamente** a falhas reais (arquivo `.dbc` corrompido, divergência SHA-256 ou quebra de reconciliação).
* **Cinza Neutro (`.privacy-cell-suppressed`):** Células suprimidas `<5` ou dados protegidos/indisponíveis — nunca exibidos como erro ou alerta vermelho.
* **Azul / Ciano (`badge-cyan`):** Contexto institucional, versão de release e metadados informativos.
