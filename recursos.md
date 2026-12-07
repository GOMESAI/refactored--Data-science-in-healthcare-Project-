# Materiais e Fontes de Referência

> **Nota de histórico (preservada do plano inicial):** Ao verificar seus arquivos no Google Drive e mensagens no Gmail no início do planejamento, não foram encontrados apostilas, planilhas de estudo ou materiais técnicos prévios salvos sobre análise de dados, SQL ou Power BI (apenas comunicações gerais de plataformas de ensino como a DIO e instituições acadêmicas como o Grupo Afya/Unigranrio). Por isso, este guia reúne fontes oficiais e materiais gratuitos alinhados ao projeto em saúde pública.

---

## 1. Fontes Oficiais de Dados e Documentação (DATASUS / SIH/SUS)

- **DATASUS / Portal de Informações de Saúde (Ministério da Saúde):**
  - Consultar o módulo de **Morbidade Hospitalar do SUS (SIH/SUS)** e a área de **Transferência de Arquivos / Documentação Técnica** para identificar quais arquivos contêm os microdados necessários (`RD` / AIH reduzida ou equivalente) versus visões tabulares no **TabNet**.
- **Documentação Técnica do SIH/SUS (a conferir na Semana 1):**
  - Dicionário de dados e notas técnicas do SIH/SUS para validar o significado, o formato e o preenchimento de:
    - `MUNIC_RES` e `MUNIC_MOV` (códigos IBGE de município — atenção ao padrão de 6 dígitos sem dígito verificador frequentemente usado no DATASUS, a confirmar na documentação);
    - `IDADE` (verificar na documentação como o SIH/SUS codifica idade em dias, meses ou anos para menores de 1 ano e demais faixas);
    - `SEXO`, `DIAG_PRINC`, `DT_INTER`, `DT_SAIDA`, `DIAS_PERM`, `VAL_TOT`;
    - `IDENT` (identificação do tipo de AIH, essencial para distinguir AIH inicial/normal de AIH de continuação).
- **Cobertura Temporal (2015–2025):**
  - Verificar diretamente no DATASUS a data da última atualização e o status de consolidação dos meses de **2025** antes de definir se o ano entra completo ou parcial na série.

---

## 2. Classificação Internacional de Doenças (CID-10)

- **Fontes oficiais da CID-10 (DATASUS / OMS):**
  - Consultar a tabela oficial da CID-10 (como a tabela CID-10 disponível no próprio DATASUS ou publicações oficiais da Organização Mundial da Saúde) para confirmar os códigos exatos de:
    - Transtornos mentais e comportamentais;
    - Transtornos do humor;
    - Episódios depressivos;
    - Lesões autoprovocadas.
- **Cuidado metodológico na consulta:**
  - Registrar no caderno da Semana 1 exatamente quais capítulos, agrupamentos e categorias da CID-10 serão incluídos no campo `DIAG_PRINC` (e verificar se há campos secundários disponíveis nos arquivos escolhidos).
  - Fundamentar na documentação da CID-10 a **distinção entre lesões autoprovocadas e tentativas de suicídio**, evitando assumir equivalência automática entre ambos.

---

## 3. Excel (Importação, Limpeza e Análise Exploratória)

- **Fundação Bradesco — Escola Virtual (Excel Básico ao Intermediário):**
  - Referência gratuita (mantida do plano inicial) para consolidar filtragem, padronização, fórmulas condicionais (`CONT.SES`, `SOMASES`, `MÉDIA`, `PROCX`/`PROCV`) e tabelas dinâmicas.
- **Aplicação prática no projeto (Semana 2):**
  - Importação de arquivos CSV/planilhas com atenção à codificação de caracteres e separadores;
  - Padronização de datas (`DT_INTER`, `DT_SAIDA`), verificação de valores ausentes/duplicados, criação das 5 faixas etárias (0 a 17 anos) e categorização dos grupos diagnósticos da CID-10.

---

## 4. Power BI (Modelagem, Medidas e Dashboard)

- **Microsoft Learn — Introdução ao Power BI:**
  - Trilha oficial gratuita (mantida do plano inicial) sobre preparação de dados no Power Query, modelagem simples de tabelas, criação de medidas DAX básicas e construção de visuais.
- **Aplicação prática no projeto (Semana 4):**
  - Construção de dashboard epidemiológico claro com filtros por ano, sexo, faixa etária e grupo diagnóstico, além de indicadores consistentes com as limitações de contagem de AIHs/internações (sem inferir contagem de pacientes únicos).

---

## 5. Checklist de Conferência antes da Extração Definitiva

- [ ] Confirmar qual formato do SIH/SUS no DATASUS disponibiliza todos os 10 campos listados em [cronograma.md](./cronograma.md#campos-a-verificar-na-extração).
- [ ] Validar os códigos CID-10 em fonte oficial.
- [ ] Confirmar o código do município de **Montes Claros (MG)** na tabela oficial utilizada pelo SIH/SUS.
- [ ] Conferir na documentação oficial o significado dos valores do campo `IDENT` e a codificação de `IDADE` para menores de 1 ano.
- [ ] Verificar a cobertura mensal disponível para **2025**.
