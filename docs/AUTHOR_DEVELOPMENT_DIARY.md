# Diário Factual de Desenvolvimento do Autor (`2026-11-28 → v4.1.0`)

**Autor:** Gabriel Gomes da Silva (`GOMESAI`)  
**Nota de Governança:** Documento complementar ao [BUILD_JOURNAL.md](./BUILD_JOURNAL.md). Cada registro abaixo ancora-se em documentos históricos reais (`docs/study_plan/notes/week-01..04.md`) e commits verificáveis do repositório, distinguindo **observações contemporâneas** de **anotações retrospectivas explícitas** (`[Anotação retrospectiva]`).

---

## 1. Concepção e Primeiros Rascunhos (`2026-11-28` → `2026-12-03`)

* **Observação factual (`2026-11-28` · Smartphone):** Escolhi construir um projeto real em saúde pública no lugar de exercícios genéricos, rascunhando a planilha inicial e a lista de variáveis (`MUNIC_RES`, `DIAG_PRINC`, `IDADE`, `SEXO`, `DT_INTER`, `DT_SAIDA`, `DIAS_PERM`, `VAL_TOT`, `IDENT`) no celular enquanto conciliava plantões e estudos de Análise e Desenvolvimento de Sistemas.
* **Migração para o Desktop (`2026-12-03`):** Estruturei os 29 marcos de 4 semanas (`week-01` a `week-04`) para controlar o aprendizado passo a passo de Python, Pandas, SQL e Power BI sobre dados públicos do SIH/SUS em Montes Claros/MG (`0–17` anos).

## 2. Primeiros Commits, Extraction Harness e Piloto (`2026-12-07` → `2026-12-10`)

* **Publicação inicial (`2026-12-07`, `d41e92a`..`94eea59`):** Subi o painel de estudos bilíngue para acompanhar entregas e prazos com links clicáveis.
* **Decisão arquitetural no fluxo local (`2026-12-08` → `2026-12-09`, `879e26c`..`1f0c6b2`):** Recusei fazer extração manual em planilhas isoladas sem trilha verificável; exigi um *Extraction Harness* integrado diretamente ao projeto para controlar download único no DATASUS (`RDMG2401.dbc`: `122.143` → `2.803` MOC → `407` `0–17` AIHs), realizar checagem humana do arquivo extraído e impor trava de cópia na interface.
* **Correção matemática e dicionário oficial (`2026-12-10`, `5f339e6`..`70075a5`):** Ao revisar os números de rejeição e as tabelas no celular, apontei que faltava reconciliar corretamente `122.143 - 119.340 = 2.803` e `2.803 - 2.396 = 407`, validar `IDENT`/`SEQ_AIH5` no `IT_SIHSUS_1603.pdf` e corrigir o transbordamento horizontal das tabelas em telas móveis.

## 3. Descobertas Clínicas Manuais e Escala `2015–2025` (`2026-12-12` → `2026-12-13`)

* **Minha auditoria na interface (`2026-12-13`, `1aa50c4`):** Testando o painel lado a lado no navegador, reportei erro no atalho de abertura da análise epidemiológica e identifiquei **uma AIH de menor de 1 ano codificada como episódio depressivo (`F328`)**, além da necessidade de cruzar lesão autoprovocada e intenção indeterminada nos diagnósticos secundários.
  * `[Anotação retrospectiva]:` *Essa inspeção humana impediu que anomalias de registro administrativo passassem silenciosamente como dados clínicos homogêneos e consolidou a regra de preservar os dados brutos com sinalização explícita de sensibilidade.*
* **Padronização em inglês, SQLite, Power BI e série completa (`2026-12-13`, `9786cc7`..`e06770c`):** Solicitei padronizar caminhos de código em inglês para avaliação técnica internacional (mantendo a UI bilíngue PT/EN), estruturar o Star Schema SQLite + pacote Power BI e processar a série completa `2015–2025` (`132/132` meses, `46.134` AIHs).

## 4. Auditoria de Privacidade Infantojuvenil, Semântica `F01` e Refinamento (`v4.1.0`)

* **Auditoria integral (`v4.1.0`):** Nesta etapa foram reveladas e corrigidas lacunas importantes:
  1. **Investigação `F01`:** Confirmamos que todas as `17` AIHs `F01` (`9` em `2024`) têm código `F012` em `14–17` anos em um único estabelecimento faturando procedimentos psiquiátricos (`0303170131` / `0303170140`), demonstrando inconsistência de codificação na origem e `0` bugs de ETL.
  2. **Exposição residual de quase-identificadores (`nascYm`, `cnes`, arrays de linha):** Embora `N_AIH` e `NASC` já estivessem fora do HTML, a revisão jurídica (`LGPD Art. 14`, `ECA Digital Lei 15.211/2025`, `Lei 15.352/2026`) mostrou risco de reidentificação indireta na camada pública. Passei a exigir isolamento estrito: camada pública agregada com supressão `<5` e auditoria por linha restrita ao ambiente local.
