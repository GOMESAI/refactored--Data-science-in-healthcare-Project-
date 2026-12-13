# Cronograma Semanal (4 Semanas + 4 Etapas de Engenharia)

Roteiro atualizado do projeto aplicado em saúde pública com arquitetura reproduzível (**DATASUS → Python + Pandas → SQL → Power BI → Relatório Técnico**): **Análise epidemiológica das internações hospitalares por transtornos mentais e comportamentais em crianças e adolescentes de Montes Claros (MG) (SIH/SUS, 2015–2025)**.

> **Observação sobre status & localização:** Este roteiro semanal de estudos (em PT-BR) complementa a documentação principal em [README.md](../../README.md) e o painel interativo bilíngue em [index.html](../../index.html). A efetiva inclusão de variáveis, anos (especialmente 2025) e indicadores depende da conferência da documentação técnica e dos resultados validados da extração.

---

## Visão Geral Integrada

| Semana / Etapa | Foco Principal | Stack | Entregáveis e Marcos Planejados |
| --- | --- | --- | --- |
| **Semana 1** | Delimitação e extração-piloto | DATASUS · SIH/SUS · Python | Conhecer o SIH/SUS; validar formato com os 10 campos, `MUNIC_RES`, CID-10 e cobertura de 2025; atualizar `config/project_config.yaml` e `docs/data_dictionary.md`; rodar `src/extract_pilot.py`. |
| **Semana 2 · Etapa 1** | **Data Engineering / Data Quality** *(Prioridade máxima)* | Python · Pandas · Pytest | Implementar importação, limpeza, padronização, filtro 0–17 anos, 5 faixas etárias e grupos CID-10 em `src/transform_clean.py`; documentar `docs/transformation_rules.md` e validar com `tests/test_data_quality.py`. |
| **Semana 3 · Etapa 2** | **Modelagem de Dados & SQL** + Análise Epidemiológica | SQL · Python | Criar modelo organizado (`sql/schema.sql`) e consultas analíticas (`sql/epidemiological_queries.sql`): série anual, sexo, 5 faixas, diagnósticos, `DIAS_PERM`/`VAL_TOT` e auditoria de `IDENT`. |
| **Semana 4 · Etapas 3 e 4** | **Business Intelligence, Reprodutibilidade & Relatório** | Power BI · Pytest · Relatório | Desenvolver dashboard real no Power BI conectado à camada tratada/SQL; validar os 7 critérios de reprodutibilidade; redigir relatório completo com seção sobre reinternações e limitações. |

---

## Semana 1 – Delimitação e extração-piloto dos dados

- **Objetivo:** Compreender a estrutura do SIH/SUS no DATASUS, configurar o ambiente reproduzível e validar os 10 campos via extração-piloto.
- **Atividades planejadas:**
  - Conhecer o SIH/SUS e o DATASUS (fluxo das AIHs e organização entre TabNet vs. microdados `RD`).
  - Validar código IBGE de Montes Claros (`MUNIC_RES`), códigos CID-10 oficiais, codificação de `IDADE` (`< 1 ano`), significado de `IDENT` e cobertura de `2025`.
  - Preencher `config/project_config.yaml` e `docs/data_dictionary.md`.
  - Executar `python -m src.extract_pilot --input data/raw/piloto_sih.csv` e registrar achados em [anotacoes/semana-01.md](./anotacoes/semana-01.md).

---

## Semana 2 (Etapa 1) – Data Engineering / Data Quality (Python + Pandas)

- **Objetivo:** Construir pipeline reproduzível, limpo e testado em Python + Pandas, preservando os dados brutos intactos em `data/raw/`.
- **Atividades planejadas:**
  - Implementar ingestão e padronização em `src/transform_clean.py` (`DT_INTER`, `DT_SAIDA`, códigos de município, sexo, idade e CID-10).
  - Verificar valores ausentes, inconsistências de preenchimento e duplicidades, registrando todas as exclusões.
  - Filtrar estritamente **0 a 17 anos** e **somente internações hospitalares** (sem urgência ambulatorial sem internação).
  - Criar as **5 faixas etárias** (`< 1 ano`, `1 a 4`, `5 a 9`, `10 a 14`, `15 a 17`) e os **4 grupos CID-10**.
  - Documentar todas as regras em `docs/transformation_rules.md` e validar com `pytest` (`tests/test_data_quality.py`).

---

## Semana 3 (Etapa 2) – Modelagem de Dados & Análise Epidemiológica (SQL)

- **Objetivo:** Estruturar as tabelas relacionais e produzir consultas SQL reproduzíveis respeitando os limites do SIH/SUS.
- **Atividades planejadas:**
  - Definir e documentar tabelas fato/dimensão e relacionamentos em `sql/schema.sql`.
  - Executar e documentar consultas em `sql/epidemiological_queries.sql`:
    - Frequência anual das internações/AIHs (observando cobertura parcial de 2025);
    - Comparação por sexo e pelas 5 faixas etárias;
    - Diagnósticos principais (`DIAG_PRINC`) mais frequentes;
    - Evolução temporal;
    - `DIAS_PERM` e `VAL_TOT` (somente se disponíveis e consistentes);
    - Investigação de continuidade via `IDENT`, sem confundir AIH de continuação com nova internação.

---

## Semana 4 (Etapas 3 e 4) – Business Intelligence, Reprodutibilidade & Relatório Técnico

- **Objetivo:** Construir dashboard real no Power BI, garantir reprodutibilidade total do repositório e entregar relatório técnico rigoroso.
- **Atividades planejadas:**
  - **Etapa 3 (Business Intelligence):** conectar Power BI à camada tratada/SQL; criar indicadores e gráficos (evolução anual, sexo, 5 faixas, CID-10, `DIAS_PERM`/`VAL_TOT`) com filtros obrigatórios (inclusive `IDENT`) e notas metodológicas visíveis.
  - **Etapa 4 (Reprodutibilidade & Relatório Técnico):**
    - Conferir os **7 artefatos de reprodutibilidade**: dicionário de dados, regras de transformação, config, código organizado, instruções de execução, dependências (`requirements.txt`) e testes (`pytest`).
    - Redigir **relatório técnico** completo (Introdução, Objetivo, Metodologia, Resultados, Discussão, Limitações e Conclusão), incluindo distinção obrigatória entre lesões autoprovocadas e tentativas de suicídio e seção específica sobre **reinternações no SIH/SUS**.
