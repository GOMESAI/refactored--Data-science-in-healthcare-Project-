# Materiais, Stack Técnica e Fontes de Referência

> **Atualização da Stack:** O projeto evoluiu de planilhas para uma arquitetura reproduzível de **Engenharia e Análise de Dados** com **Python + Pandas**, **SQL**, **Pytest** e **Power BI**, alinhada a vagas de tecnologia em dados e rigor epidemiológico.

---

## 1. Fontes Oficiais de Dados e Documentação (DATASUS / SIH/SUS)

- **DATASUS / Portal de Informações de Saúde (Ministério da Saúde):**
  - Consultar o módulo de **Morbidade Hospitalar do SUS (SIH/SUS)** e a área de **Transferência de Arquivos / Documentação Técnica** (`RD` / AIH reduzida vs. TabNet).
- **Documentação Técnica do SIH/SUS (conferir antes da extração final):**
  - Dicionário oficial para validar `MUNIC_RES`, `MUNIC_MOV` (padrão IBGE), `IDADE` (codificação de menores de 1 ano), `SEXO`, `DIAG_PRINC`, `DT_INTER`, `DT_SAIDA`, `DIAS_PERM`, `VAL_TOT` e `IDENT` (AIH inicial vs. continuação).
- **Cobertura Temporal (2015–2025):**
  - Verificar diretamente no DATASUS a consolidação mensal de **2025** antes de incluí-lo em tendências anuais.

---

## 2. Classificação Internacional de Doenças (CID-10)

- **Fontes oficiais da CID-10 (DATASUS / OMS):**
  - Confirmar exatamente os códigos incluídos em `DIAG_PRINC` para transtornos mentais e comportamentais, transtornos do humor, episódios depressivos e lesões autoprovocadas.
  - Fundamentar a **distinção entre lesões autoprovocadas e tentativas de suicídio**, evitando assumir equivalência automática.

---

## 3. Python + Pandas & Qualidade de Dados (Etapa 1 / Semana 2)

- **Python & Pandas (Documentação Oficial / ETL):**
  - Ingestão de CSVs com controle de `dtype` e encoding (`src/extract_pilot.py`), padronização de datas (`pd.to_datetime`), filtros configuráveis via YAML (`config/project_config.yaml`), categorização das 5 faixas etárias e grupos CID-10 (`src/transform_clean.py`).
- **Pytest & Qualidade de Dados (Etapa 4 / Verificação Contínua):**
  - Escrever e rodar testes automatizados (`pytest`) em `tests/test_data_quality.py` para validar schema dos 10 campos, faixa `0–17`, consistência `DT_SAIDA >= DT_INTER` e auditoria de exclusões.

---

## 4. SQL & Modelagem Relacional (Etapa 2 / Semana 3)

- **SQL para Análise Epidemiológica:**
  - Modelagem estrela/relacional (`sql/schema.sql`: fato de registros de AIH + dimensões de faixa etária, grupo CID-10 e tipo de AIH `IDENT`) e consultas agregadas (`sql/epidemiological_queries.sql`) com `GROUP BY`, `JOIN`, `COUNT`, `AVG` e `SUM` — sempre rotulando contagens de AIHs/internações, nunca pacientes únicos.

---

## 5. Power BI (Etapa 3 / Semana 4)

- **Microsoft Learn — Introdução ao Power BI:**
  - Conexão direta à base tratada/SQL, criação de medidas DAX explícitas (ex.: contagem de AIHs iniciais vs. continuações via `IDENT`), segmentações por ano, sexo, faixa etária e grupo diagnóstico, e cartões de ressalva metodológica visíveis no painel.

---

## 6. Checklist de Pré-Extração e Reprodutibilidade

- [ ] Confirmar qual formato do SIH/SUS no DATASUS disponibiliza todos os 10 campos listados em [docs/data_dictionary.md](./docs/data_dictionary.md).
- [ ] Validar códigos CID-10 oficiais e registrar em `config/project_config.yaml`.
- [ ] Confirmar código IBGE de **Montes Claros (MG)** no SIH/SUS.
- [ ] Conferir valores de `IDENT` e codificação de `IDADE` para `< 1 ano`.
- [ ] Verificar cobertura mensal disponível para **2025**.
- [ ] Garantir ambiente Python instalado (`pip install -r requirements.txt`) e testes passando (`pytest -v`).
