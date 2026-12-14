# Diário de Desenvolvimento — Trajetória Cronológica em 1ª Pessoa (`2026-11-28` → `v4.1.0`)

**Autor:** Gabriel Gomes da Silva (`GOMESAI`)  
**Contexto do Autor:** Técnico em Enfermagem servidor público (`HUCF/Unimontes`, 8+ anos no SUS) · Estudante de Análise e Desenvolvimento de Sistemas (`Afya`, ingresso `Dez/2026`) · Avaliador de Modelos de IA (`Outlier AI` & `OneForma`) · Aluno `Bootcamp Itaú + DIO — Java com IA` (`22%`) · Inglês `A2` em curso remoto.  
**Documentos Relacionados:** [BUILD_JOURNAL.md](./BUILD_JOURNAL.md) (síntese executiva) · [DIARY_SYNC_PROTOCOL.md](./DIARY_SYNC_PROTOCOL.md) (protocolo permanente pós-validação).

> **Regra de Integridade Narrativa & Proveniência:** Este diário preserva a perspectiva real de um estudante em transição para Engenharia e Ciência de Dados em Saúde, sem inventar datas, citações ou conhecimentos não documentados. Cada registro distingue explicitamente:
> - **`[Registro original do autor]`** — decisões, descobertas ou pedidos registrados diretamente por mim ao longo do projeto;
> - **`[Registro técnico verificado]`** — evidência objetiva extraída de commits Git, scripts Python, bancos SQLite, testes `pytest` ou inspeção em navegador;
> - **`[Reconstrução retrospectiva]`** — contextualização organizada posteriormente com base em histórico técnico verificável;
> - **`[Limitação documental]`** — ponto em que não existem registros automáticos suficientes para precisar horário ou evidência primária.

---

## 1. Memória Histórica & Revisões de Decisões Arquiteturais

Decisões anteriores nunca são apagadas deste projeto; quando amadurecem ou mudam de rumo, a revisão fica registrada abaixo com seu motivo real:

| Período | Decisão / Hipótese Inicial | Revisão Adotada | Motivação Técnica / Científica Real | Evidência |
| :--- | :--- | :--- | :--- | :--- |
| **`2026-11-28` → `2026-12-08`** | Rascunho manual em planilha no celular / Excel para organizar campos do SIH/SUS. | Substituir por **Extraction Harness integrado em Python/Pandas** dentro do projeto. | Planilhas manuais não garantiam integridade SHA-256, deduplicação idempotente nem reprodutibilidade entre execuções. | Commit `879e26c`, `acquisition/` |
| **`2026-12-09` → `2026-12-10`** | Exibir diferença bruta total (`122.143 − 407 = 121.736`) como bloco único de rejeição. | **Reconciliação matemática por estágio** separando território (`119.340`) de corte etário (`2.396`). | Evitar confundir AIHs de outros municípios com rejeições dentro da população residente de Montes Claros (`314330`). | Commit `5f339e6`, `src/validate_data.py` |
| **`2026-12-10` → `2026-12-13`** | Navegação sequencial por abas independentes no painel único (`v2.x`). | **Quantum Research Workspace** com diretório hierárquico em 5 pastas e trilhas Executiva/Técnica. | Reduzir atrito de leitura para públicos distintos (gestores/recrutadores vs. engenheiros/auditores). | Commits `3bcff25`, `d432940` |
| **`2026-12-13` (`v4.0.0`)** | Estrutura mista de nomes de arquivos em português e inglês na raiz e `docs/`. | **Padronização 100% inglês** em arquivos/código SQL, mantendo **painel estritamente bilíngue (`EN`/`PT-BR`)**. | Melhorar leitura e avaliação por recrutadores e times técnicos internacionais sem perder acessibilidade em português. | Commit `9786cc7`, `sql/`, `bi/` |
| **`2026-12-13` (`v3.1.0`) → `2026-12-14` (`v4.1.0`)** | Exibir tabelas de casos sinalizados (`ALERT-01..`, `nascYm` `AAAA-MM`, `CNES`) sanitizados diretamente no HTML público e Markdown. | **Isolamento estrito em 2 ambientes + supressão `<5`** (`src/privacy_filter.py`), removendo arrays por linha, `nascYm`, `CNES` e `PROC_REA` de todo artefato público. | Reanálise jurídica (`LGPD Art. 14`, `ECA Digital Lei 15.211/2025`, `Lei 15.352/2026`, `CD/ANPD nº 1/2023`) mostrou risco de reidentificação indireta de menores em município único (`314330`). | Commit `cd2fa3f`, `src/privacy_filter.py` |

---

## 2. Linha do Tempo Cronológica Factual (`2026-11-28` → `2026-12-13`)

### Entrada 01 — `2026-11-28` a `2026-12-06` · Concepção, Plano de 4 Semanas e Migração para o Computador
* **Proveniência:** `[Registro original do autor · pré-Git]` + `[Limitação documental]`
* **O que eu estava desenvolvendo:** Comecei rascunhando uma planilha de estudos no celular (`2026-11-28`) buscando um problema real ligado à minha rotina na saúde pública para aprender Python, Pandas, SQL e Power BI, em paralelo ao meu ingresso em ADS e ao bootcamp `Itaú + DIO`. Em `2026-12-03`, migrei o planejamento para o computador e estruturei 29 marcos distribuídos em 4 semanas (`docs/study_plan/notes/week-01..04.md`).
* **Limitação documental explícita:** `[Limitação documental]` Não existem commits Git anteriores a `2026-12-07` (`d41e92a`), e os arquivos `docs/study_plan/notes/week-01..04.md` mantêm o campo de período como modelo em branco (`____/____/______`); logo, não há carimbo automático de hora para rascunhos individuais dessa primeira semana.

### Entrada 02 — `2026-12-07` (`d41e92a`..`b7ac9a7`) · Primeiros Commits, Painel Bilíngue e Dicionário SIH/SUS
* **Proveniência:** `[Registro técnico verificado]` + `[Reconstrução retrospectiva]`
* **Contexto e decisão:** Publiquei o repositório inicial (`d41e92a`) e subi o painel interativo bilíngue (`f8a9d7d`..`b7ac9a7`) para acompanhar os marcos e a delimitação (`Montes Claros/MG · 0–17 anos · 2015–2025 · X60–X84 ≠ tentativa de suicídio`).
* **Aprendizado:** `[Reconstrução retrospectiva]` Percebi rapidamente que o painel web só fazia sentido se deixasse de ser uma vitrine de estudo estática e passasse a refletir processamento real sobre arquivos oficiais do DATASUS.

### Entrada 03 — `2026-12-08` a `2026-12-10` (`879e26c`..`70075a5`) · Extraction Harness, Piloto `RDMG2401` e Reconciliação
* **Proveniência:** `[Registro original do autor]` + `[Registro técnico verificado]`
* **O que identifiquei e decidi:** Recusei seguir com extração manual em planilhas isoladas e exigi um **Extraction Harness local** em Python dentro do próprio repositório (`879e26c`, `6dbf915`), mantendo o download em massa (`Modo 3`) travado por padrão enquanto validávamos uma única competência piloto (`RDMG2401.dbc`: `122.143` → `2.803` MOC → `407` AIHs `0–17`). Ao conferir os resultados no celular e no computador, solicitei correção da fórmula de reconciliação (`5f339e6`), conferência de `IDENT` e `SEQ_AIH5` frente ao documento oficial `IT_SIHSUS_1603.pdf` (`067fdba`) e correção de quebra de tabelas no mobile e exportação PDF A4 (`70075a5`).
* **Evidência:** Logs do piloto, `docs/pilot_extraction_report.md`, `docs/temporal_coverage_report.md`.

### Entrada 04 — `2026-12-12` (`fd7eb03`..`2b74d93`) · Expansão Epidemiológica, Coorte 2024 (`12m`) e Governança Apache-2.0
* **Proveniência:** `[Registro técnico verificado]` + `[Registro original do autor]`
* **Implementação e resultados:** Estruturamos os cruzamentos CID-10 Cap. V × idade normalizada, varredura de diagnósticos secundários (`DIAGSEC1..9`), separação de `X60–X84` (Grupos A/B/C), permanência (`DIAS_PERM`) e coorte anual completa de `2024` (`5.281` AIHs `0–17`, `115` Cap. V — commit `56af5b7`). Após enfrentar bloqueios de regra da branch `main` no PowerShell, adotei fluxo por branch/PR, licença `Apache-2.0`, scanner defensivo (`security_guard.py`), manifesto `SHA-256` e template de PR (`e091dd0`, `2b74d93`).

### Entrada 05 — `2026-12-13` (`3bcff25`..`e06770c`) · Quantum Workspace, Minha Descoberta Clínica `<1a F328` e Série `2015–2025`
* **Proveniência:** `[Registro original do autor]` + `[Registro técnico verificado]`
* **Descoberta humana decisiva (`1aa50c4`):** Testando o painel `v3.0.0` (`3bcff25`, `d432940`) diretamente na tela ao lado, notei dois problemas concretos: o atalho para abrir a análise epidemiológica falhava e havia **uma AIH com idade menor que 1 ano classificada como episódio depressivo (`F328`)**, além da necessidade de cruzar melhor diagnósticos secundários de autolesão e intenção indeterminada. A solução adotada preservou integralmente os microdados aceitos sem exclusão silenciosa, criando análise de sensibilidade e vigilância `Y10–Y34` / `T36–T50`.
* **Escala completa (`9786cc7`..`e06770c`, `v4.0.0–v4.0.1`):** Padronizamos o repositório para inglês (mantendo o painel bilíngue `EN`/`PT-BR`), implementamos o Star Schema SQLite (`src/sql_warehouse.py`, **`10/10` queries `SQL == Python`**), o pacote semântico Power BI (`bi/`), análise fatorial em 6 dimensões e executamos o Modo 3 autorizado para todos os **`132/132` meses (`2015–2025`: `14.308.588` brutas → `46.134` AIHs `0–17`, `715` Cap. V)**, publicando a primeira versão do [BUILD_JOURNAL.md](./BUILD_JOURNAL.md) (`e06770c`).

---

## 3. Registros Detalhados da Execução Atual (`2026-12-14` · `v4.1.0`)

### Entrada 06 — `2026-12-14` (`cd2fa3f`) · Auditoria Semântica CID-10 (`F012`), Blindagem de Privacidade Infantojuvenil (`<5`), Refinamento UX & Sandbox Operacional
* **Etapa do desenvolvimento:** Evolução `v4.0.1` → `v4.1.0` na branch isolada `v4.1.0-audit-privacy-semantic` (`[Registro técnico verificado]`).
* **Contexto e problemas identificados:**
  1. Na série `2015–2025` (`715` AIHs Cap. V), existiam **registros de demência vascular (`F01`) em adolescentes** (`n=9` em `2024`; `n=17` na série) sem explicação forense documentada.
  2. Embora `N_AIH` e `NASC` completos já tivessem sido retirados do `index.html`, a inspeção de segurança/privacidade detectou vazamento residual de quase-identificadores na camada pública: array `research_explorer_records`, `flagged_records`, `nascYm`, `procRea`, tabelas Markdown com `COBRANCA/CNES` e o campo `chapter_v_top_cnes` dentro de `factorial_profile.ward_specialty_and_network` contendo códigos de hospital com frequência `1`.
  3. Textos da Capa e do Resumo Executivo repetiam explicações técnicas, faltava padrão de 6 perguntas, e o Harness Demo precisava demonstrar falhas reais de validação sem tocar nos dados oficiais.
* **Investigação realizada (`[Registro técnico verificado]`):**
  * **Auditoria `F01` (`src/cid10_semantic.py`):** Conferimos diretamente no Parquet `data/validated/RDMG_2015_2025_validated.parquet` (`46.134` linhas). Todas as `17` AIHs `F01` (`2023–2025`) têm código `F012`, idade entre `14` e `17` anos (`COD_IDADE=4`), `0` erros de transformação ETL, `100%` concentradas em `1` único estabelecimento (`ESPEC=87`, `CAR_INT=02`, `IDENT=1`, `SEQ_AIH5=000`, `VAL_TOT=0.0`) faturando procedimentos psiquiátricos SIGTAP (`0303170131` risco elevado de suicídio e `0303170140` contenção de crise). Também foram auditados `<5` casos `F00/F03` (`11–17a`) e `48` `F068` (`2015–2016`) pareados a SIGTAP odontológico (`0414020413`), além de `IDENT='1'` em `100%` da série (`unique_patients_identifiable=False`).
  * **Matriz legal (`docs/PRIVACY_POLICY_AND_NORMATIVE_MATRIX.md`):** Levantamos o marco vigente (`LGPD Art. 14`, `ECA`, `ECA Digital Lei 15.211/2025`, `Lei 15.352/2026`, `Enunciado CD/ANPD nº 1/2023`).
* **Dificuldades técnicas encontradas e corrigidas durante a verificação:**
  1. **Exposição oculta de `CNES` na seção fatorial:** A primeira execução de `audit_public_artifact_privacy` falhou em `index.html` (`PRIV_QUASI_CNES`) porque `factorial_profile.ward_specialty_and_network.chapter_v_top_cnes` ainda carregava códigos hospitalares (`count=1`). Corrigido anonimizando para `ESTABLISHMENT_01..` e aplicando máscara `<5`.
  2. **Bug de dupla sanitização (idempotência):** Na primeira inspeção visual no Microsoft Edge CDP, a rota `research/icd10` exibiu apenas `1` célula `.privacy-cell-suppressed` em vez da matriz completa porque `_sanitize_epidemio_block` era chamado duas vezes durante `build_dashboard_snapshot()`, sobrescrevendo `total: None` como `'0'` na segunda passagem. Corrigido com guarda idempotente (`_privacy_masked` e preservação de `rule_summary_public`), elevando a exibição verificada para **`25` células protegidas no desktop (`47` no mobile)**.
  3. **Fallback de idade bruta em `_four_band_age` e assinatura de inventário:** Adicionado fallback de `COD_IDADE` + `IDADE` quando `IDADE_ANOS` está ausente, e ajustada a chamada de `build_auditable_inventory(root_dir=..., out_path=...)`.
  4. **Reset de conexão loopback no Edge Headless:** A carga de `index.html` via `127.0.0.1` no sandbox gerou `net::ERR_CONNECTION_RESET`; contornamos executando o QA automatizado diretamente via URI local `file:///` (`--allow-file-access-from-files`), confirmando carregamento integral.
* **Implementações e alterações executadas:** Criação de `src/cid10_semantic.py`, `src/privacy_filter.py` e `src/audit_inventory.py`; atualização de `acquisition/services/dashboard_sync.py`, `acquisition/services/security_guard.py`, `assets/js/project-profile.js`, `assets/js/navigation-schema.js`, `assets/js/search-index.js`, `assets/js/workspace-shell.js`, `assets/css/workspace.css` e `index.html` (Seção 1.6 Semântica + Modo Público Protegido + Seção 3 Sandbox 9 Etapas com 4 cenários sintéticos claramente rotulados); 6 documentos em `docs/` e 3 novas suítes em `tests/`.
* **Resultado observado e evidências:** Commit local `cd2fa3f` em `v4.1.0-audit-privacy-semantic`; `pytest -q` com **`72 passed in 21.26s`** (`0` falhas); `audit_public_artifact_privacy(...) == []` em `index.html` e relatórios públicos; `security-audit` com `0 CRITICAL / 0 HIGH / 0 MEDIUM`; inventário com `104` artefatos versionados + `3` fronteiras restritas; Microsoft Edge CDP QA em `1440×900` e `375×812` com **`0` erros de console** e **`0px` de overflow**.
* **Aprendizado e limitações:** Aprendi na prática que privacidade em dados públicos exige auditoria automatizada de saída — não basta remover `N_AIH` se um array secundário de estabelecimento ou uma segunda passagem de função apagar a supressão `<5`. Permanecem intencionalmente fora da versão pública a montagem visual do arquivo `.pbix` no Power BI Desktop (camada semântica em `bi/` pronta) e taxas individuais de reinternação (impossíveis nos microdados `RD` públicos).
* **Próximas ações recomendadas:** Consolidar esta memória histórica com sincronização permanente obrigatória (Entrada 07) antes da revisão humana para eventual PR/merge na `main`.

### Entrada 07 — `2026-12-14` · Consolidação Histórica, Protocolo Permanente de Sincronização & Integração no Workspace
* **Etapa do desenvolvimento:** Etapa Final Obrigatória pós-auditoria `v4.1.0` na branch `v4.1.0-audit-privacy-semantic` (`[Registro técnico verificado]`).
* **Contexto e motivação:** Embora o `BUILD_JOURNAL.md` resumisse a história e a primeira versão do `AUTHOR_DEVELOPMENT_DIARY.md` existisse após `cd2fa3f`, ainda faltavam: (1) explicitar a **memória de decisões substituídas**, (2) registrar detalhadamente as descobertas e correções técnicas da própria execução `v4.1.0`, (3) instituir uma **regra permanente automatizada** para que nenhuma atualização futura fique sem registro pós-verificação no diário e (4) integrar essa visão cronológica completa e filtrável de proveniência no Quantum Research Workspace sem duplicar painéis.
* **Implementação executada:**
  1. Criadas as regras permanentes [`.agent/rules/diary-sync-protocol.md`](../.agent/rules/diary-sync-protocol.md) e [`docs/DIARY_SYNC_PROTOCOL.md`](./DIARY_SYNC_PROTOCOL.md) com os 13 gatilhos e fluxo obrigatório de 9 etapas pós-teste, reforçadas no [`.github/pull_request_template.md`](../.github/pull_request_template.md) e rastreadas no manifesto (`src/audit_inventory.py`, `security_guard.py`).
  2. Consolidado este diário (`docs/AUTHOR_DEVELOPMENT_DIARY.md`) e atualizado [`docs/BUILD_JOURNAL.md`](./BUILD_JOURNAL.md) com o Marco #8 (`v4.1.0`).
  3. Integrado no renderer existente `#docs/build-journal` em `assets/js/workspace-shell.js` (zero painéis duplicados) o Marco #8, selos de proveniência (`Pré-Git / Retrospectiva`, `Git Verificado`, `Execução v4.1.0`), blocos colapsáveis de **Revisões Metodológicas** e **Protocolo Permanente de Sincronização**, além de atalhos diretos para `research/icd10`, `research/epidemiology` e `audit/harness-demo`.
* **Evidências e testes vinculados:** Suíte expandida com `tests/test_diary_consolidation_and_sync.py`, verificação integral `pytest -v`, `audit_public_artifact_privacy`, `security-audit`, `build_auditable_inventory()`, `build-manifest` e inspeção no Edge Headless (`1440×900` e `375×812`) após a última edição.
* **Próxima ação do autor:** Revisar a branch `v4.1.0-audit-privacy-semantic` localmente e decidir o momento de abrir o Pull Request para `main` e realizar `git push`.

### Entrada 08 — `2026-12-14` (`v4.1.1`) · Publicação em `main`, Projeto Power BI `.pbip` (`DAX <5`) & Encerramento Metodológico de Reinternações
* **Etapa do desenvolvimento:** Publicação em `main` e resolução rigorosa das duas pendências registradas ao fim da `v4.1.0` (`[Registro técnico verificado]` + `[Registro original do autor]`).
* **Contexto e decisão:** Após aprovar o merge `--ff-only` para `main` e o `git push origin main` (`5075042`), solicitei resolver de forma definitiva as pendências remanescentes de Power BI e reinternações sem comprometer o rigor científico ou fabricar artefatos falsos.
* **Investigação e limites verificados:**
  1. Verificamos no ambiente local que o aplicativo **Microsoft Power BI Desktop (`PBIDesktop.exe`)** não está instalado nesta máquina, e um arquivo `.pbix` binário fechado só pode ser compilado pela interface gráfica do Windows.
  2. Confirmamos novamente que todas as `46.134` AIHs da série `2015–2025` têm `IDENT = '1'` (`0` `IDENT = '5'`), sem chave longitudinal de paciente nos microdados `RD*.dbc`, impossibilitando taxas individuais sem violar acurácia e proteção infantojuvenil (`LGPD Art. 14` / `ECA Digital`).
* **Implementação executada:**
  1. **Power BI Git-Nativo (`.pbip` + DAX `<5`):** Criado o projeto completo [`bi/sihsus_analytics.pbip`](../bi/sihsus_analytics.pbip) (`SemanticModel/model.bim` com 7 tabelas Star Schema, 6 relacionamentos `1:*` e medidas com supressão `<5` + `F01`, e `Report/report.json` em 4 páginas), além da Seção 5 em `bi/dax_measures.dax` e atualização de [`bi/POWERBI_INTEGRATION_GUIDE.md`](../bi/POWERBI_INTEGRATION_GUIDE.md).
  2. **Fronteira Formal de Reinternações:** Criado [`docs/READMISSION_METHODOLOGICAL_BOUNDARY.md`](./READMISSION_METHODOLOGICAL_BOUNDARY.md) encerrando formalmente taxas individuais como limite estrutural da base `RD`, acompanhado da especificação SQL não executada de prontidão para futuro linkage aprovado em **CEP/CONEP** ([`sql/future_readmission_linkage_spec.sql`](../sql/future_readmission_linkage_spec.sql)).
* **Evidências e resultado observado:** `pytest -q` validado com **`79 passed in 52.52s`** (`tests/test_bi_pbip_and_readmission_boundary.py`), `audit_public_artifact_privacy == []`, zero caminhos locais expostos, inventário e manifesto SHA-256 atualizados antes do `git push origin main`.
* **Limitação honesta preservada:** A geração eventual de um arquivo `.pbix` binário continua dependente apenas de abrir `bi/sihsus_analytics.pbip` no Power BI Desktop quando instalado no Windows.

### Entrada 09 — `2026-12-14` (`v4.1.2`) · Correção do Fluxo Executiva ↔ Harness ↔ Auditoria, Reordenação Guiada & QA Completo EN/PT-BR
* **Etapa do desenvolvimento:** Correção de usabilidade reportada em uso real e validação bilíngue integral (`v4.1.2`, branch `main`).
* **Contexto e bug identificado (`[Registro original do autor]`):** Ao testar o painel ao vivo pela aba **Análise Executiva** e abrir o **Sandbox Operacional do Harness**, notei que ficava preso sem conseguir retornar ou navegar confortavelmente pela categoria **05. Execução & Auditoria**, além da necessidade de reordenar os 4 botões de atalho da Análise Executiva em sequência lógica de leitura (`1. README Completo` → `2. Sandbox Operacional` → `3. Matriz Semântica CID-10 & F01` → `4. Gráficos 2015–2025`).
* **Investigação e causas-raiz encontradas (`[Registro técnico verificado]`):**
  1. `renderWorkspaceShell()` em `assets/js/workspace-shell.js` chamava `ensureParentExpanded()` em toda renderização, travando a pasta ativa `cat-audit` aberta mesmo quando clicada na barra lateral.
  2. O botão de lente superior `Executivo / Executivo` apenas mantinha a rota atual (`audit/harness-demo`, lente técnica) sem retornar à última rota executiva (`lastExecRoute`).
  3. O breadcrumb `05. Execução & Auditoria` apontava para o primeiro item (`audit/harness-demo`), virando um clique nulo quando o usuário já estava no Sandbox; além disso, faltava listener de `popstate` para o botão Voltar do navegador.
* **Implementação executada:**
  * Removido `ensureParentExpanded()` de `renderWorkspaceShell()` (mantendo expansão automática apenas em `navigateTo`), adicionado rastreamento `lastExecRoute`/`lastTechRoute` nos botões de lente do topo, adicionado `popstate`, corrigido `getBreadcrumbs()` em `assets/js/navigation-schema.js` para apontar para `audit/modes` quando em `audit/harness-demo`, atualizados selos residuais `12/132` → `132/132`, e reordenados os 4 botões de ação da Análise Executiva na ordem exata solicitada.
* **Evidências e resultado observado:** Suíte ampliada para **`81` testes (`pytest -q`: `81 passed`)** com novos testes em `tests/test_executive_refinement_and_harness_demo.py`; inspeção completa no **Microsoft Edge Headless (CDP)** percorrendo **todas as `43` rotas em `EN` e todas as `43` rotas em `PT-BR`** (`bad_routes: []`, **`0px` overflow** em desktop e `375×812` mobile, `console_or_runtime_errors: []`, alternância de tema, busca `F012` e retorno `Executiva -> Harness -> 05. Execução & Auditoria -> Executivo` 100% operacionais).

---

## 4. Procedimento Permanente — Sincronização Contínua do Diário

Toda alteração futura neste repositório que acione qualquer dos **13 gatilhos** descritos em [`docs/DIARY_SYNC_PROTOCOL.md`](./DIARY_SYNC_PROTOCOL.md) (módulos, pipeline, correções, validação, investigação científica, SQL/BI, controles de privacidade, testes ou documentação) **deve** atualizar este diário **ao final da execução verificada**, vinculando evidências reais, mantendo zero dados identificáveis e respeitando o princípio de nunca registrar entregas planejadas como concluídas.
