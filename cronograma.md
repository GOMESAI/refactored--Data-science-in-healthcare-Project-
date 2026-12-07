# Cronograma Semanal (4 Semanas)

Roteiro atualizado do projeto aplicado em saúde pública: **Análise epidemiológica das internações hospitalares por transtornos mentais e comportamentais em crianças e adolescentes de Montes Claros (MG) (SIH/SUS, 2015–2025)**.

> **Observação sobre status:** Este documento descreve o planejamento metodológico e operacional. A efetiva inclusão de variáveis, anos (especialmente 2025) e indicadores depende da conferência da documentação técnica e dos resultados da extração-piloto.

---

## Visão Geral

| Semana | Foco Principal | Entregáveis e Marcos Planejados |
| --- | --- | --- |
| **Semana 1** | Delimitação e extração dos dados | Conhecer o SIH/SUS e o DATASUS; identificar tabelas/arquivos adequados; planejar extração de residentes em Montes Claros (`MUNIC_RES`); verificar campos, CID-10 e cobertura temporal; realizar extração-piloto. |
| **Semana 2** | Organização, limpeza e tratamento | Importar dados no Excel; organizar variáveis e padronizar registros; verificar ausentes, inconsistências e duplicidades; filtrar 0–17 anos; agrupar faixas etárias e diagnósticos; documentar critérios de limpeza. |
| **Semana 3** | Análise epidemiológica | Analisar frequência anual; comparar por sexo e faixa etária; identificar diagnósticos mais frequentes; avaliar evolução temporal; analisar permanência e valores (se disponíveis/consistentes); investigar continuidade de AIH (`IDENT`). |
| **Semana 4** | Dashboard e relatório técnico | Construir dashboard no Power BI; elaborar indicadores e gráficos; interpretar resultados com cautela; redigir relatório técnico completo com conclusões compatíveis com os dados analisados e seção sobre reinternações/limitações. |

---

## Semana 1 – Delimitação e extração dos dados

- **Objetivo da semana:** Compreender a estrutura do SIH/SUS no DATASUS e validar a viabilidade técnica da extração antes de consolidar toda a série histórica.
- **Atividades planejadas:**
  - Conhecer o SIH/SUS e o DATASUS (fluxo de produção das AIHs e organização dos arquivos públicos).
  - Identificar as tabelas e os formatos de arquivos adequados para a pesquisa (ex.: TabNet vs. arquivos de microdados mensais/anuais do SIH/SUS, avaliando quais campos cada formato disponibiliza).
  - Planejar a extração dos registros de residentes em Montes Claros (MG), utilizando `MUNIC_RES` como critério geográfico principal (e avaliando `MUNIC_MOV` para eventual análise complementar).
  - Verificar os campos disponíveis, os códigos CID-10 pertinentes (em fontes oficiais) e a cobertura temporal de 2015 a 2025 (checando se 2025 está completo ou parcial).
  - Fazer uma **extração-piloto** antes de consolidar toda a série histórica, registrando problemas e decisões em [anotacoes/semana-01.md](./anotacoes/semana-01.md).

---

## Semana 2 – Organização, limpeza e tratamento

- **Objetivo da semana:** Estruturar uma base limpa, padronizada e rastreável no Excel, preservando a integridade das variáveis originais.
- **Atividades planejadas:**
  - Importar os dados extraídos para o Excel.
  - Organizar as variáveis e padronizar os registros (datas, códigos de município, sexo, idade e códigos CID-10).
  - Verificar valores ausentes, inconsistências de preenchimento e eventuais duplicidades.
  - Filtrar exclusivamente a população de **0 a 17 anos** e garantir que constem apenas internações hospitalares (sem atendimentos de urgência sem internação).
  - Organizar as idades nas **cinco faixas etárias** definidas:
    1. Menores de 1 ano
    2. 1 a 4 anos
    3. 5 a 9 anos
    4. 10 a 14 anos
    5. 15 a 17 anos
  - Organizar os **grupos de diagnósticos** na CID-10 (transtornos mentais e comportamentais; transtornos do humor; episódios depressivos; lesões autoprovocadas), respeitando a classificação oficial conferida na Semana 1.
  - Documentar todos os critérios utilizados na limpeza e nas eventuais exclusões de registros.

---

## Semana 3 – Análise epidemiológica

- **Objetivo da semana:** Produzir leitura epidemiológica descritiva e crítica dos registros tratados, respeitando as limitações do sistema de informação.
- **Atividades planejadas:**
  - Analisar a frequência das internações por ano (observando eventuais quebras ou cobertura incompleta, sobretudo em 2025).
  - Comparar os registros por sexo e por faixa etária (nos 5 estratos definidos).
  - Identificar os diagnósticos mais frequentes dentro dos grupos selecionados.
  - Avaliar a evolução temporal dos registros ao longo do período disponível.
  - Analisar dias de permanência (`DIAS_PERM`) e valores registrados (`VAL_TOT`), **quando disponíveis e consistentes** na extração.
  - Investigar os registros de continuidade de AIH por meio do campo `IDENT` (e da documentação oficial), **sem confundi-los automaticamente com novas internações**.

---

## Semana 4 – Dashboard e relatório técnico

- **Objetivo da semana:** Consolidar a análise visual no Power BI e entregar um relatório técnico transparente, rigoroso e alinhado aos limites dos dados públicos.
- **Atividades planejadas:**
  - Construir dashboards no Power BI a partir da base tratada e documentada.
  - Elaborar indicadores e gráficos claros (evolução anual, distribuição por sexo, faixa etária, grupos diagnósticos, além de permanência/valores se consistentes).
  - Interpretar os resultados com cautela epidemiológica (incluindo a distinção obrigatória entre lesões autoprovocadas e tentativas de suicídio, sem presumir equivalência automática).
  - Produzir **relatório técnico** contendo:
    - Introdução;
    - Objetivo;
    - Metodologia (incluindo critérios de extração, limpeza e agrupamento CID-10);
    - Resultados;
    - Discussão (com interpretação compatível com o escopo e sem extrapolação causal);
    - Limitações (incluindo a seção específica sobre reinternações e identificação de AIH).
  - Apresentar conclusões compatíveis exclusivamente com os dados efetivamente analisados.

---

## Campos a Verificar na Extração

Antes de iniciar a consolidação da série histórica, verificar a disponibilidade e o significado exato dos seguintes campos nos arquivos selecionados:

| Campo | Descrição esperada | Status de verificação |
| --- | --- | --- |
| `MUNIC_RES` | Município de residência (critério geográfico principal) | A verificar na extração-piloto |
| `MUNIC_MOV` | Município de internação (eventual análise complementar) | A verificar na extração-piloto |
| `DIAG_PRINC` | Diagnóstico principal (CID-10) | A verificar na extração-piloto |
| `SEXO` | Sexo | A verificar na extração-piloto |
| `IDADE` | Idade (atenção à unidade/codificação no SIH/SUS, ex.: menores de 1 ano) | A verificar na extração-piloto |
| `DT_INTER` | Data da internação | A verificar na extração-piloto |
| `DT_SAIDA` | Data da saída | A verificar na extração-piloto |
| `DIAS_PERM` | Dias de permanência | A verificar na extração-piloto |
| `VAL_TOT` | Valor total da AIH | A verificar na extração-piloto |
| `IDENT` | Identificação do tipo de AIH | A verificar na extração-piloto |

> **Regra de validação:** Não presumir que todos os campos estarão disponíveis em qualquer tabela ou formato de extração (por exemplo, extrações tabulares resumidas do TabNet vs. microdados do SIH/SUS). Conferir a documentação técnica oficial e registrar eventuais ausências ou limitações.

---

## Reinternações e Limitações Metodológicas

A possibilidade de estudar reinternações deve ser tratada de forma explícita como uma limitação central do uso isolado dos dados públicos do SIH/SUS:

- A base pública do SIH/SUS **não oferece, por si só, um identificador individual estável** que permita acompanhar com segurança o mesmo paciente ao longo do tempo.
- **Diretrizes obrigatórias para a análise e o relatório:**
  - **Não afirmar** que registros diferentes pertencem à mesma pessoa.
  - **Não calcular taxa individual de reinternação** sem uma fonte que permita vinculação segura e autorizada dos pacientes.
  - **Diferenciar claramente** quantidade de internações, quantidade de Autorizações de Internação Hospitalar (AIHs) e quantidade de pacientes.
  - **Investigar o campo `IDENT`** (identificação do tipo de AIH) e a documentação oficial correspondente, distinguindo registros de continuação de internações independentes.
  - **Explicar** no relatório como a ausência de identificação individual limita o acompanhamento longitudinal e a mensuração de reinternações.
  - **Apresentar essa limitação** como questão metodológica relevante e como oportunidade para futuras pesquisas com bases adequadamente vinculadas e devidamente autorizadas.

---

## Produto Final

1. **Base de dados organizada e documentada**, respeitando a natureza pública e agregada/não identificada dos dados utilizados.
2. **Dashboard epidemiológico no Power BI**.
3. **Relatório técnico** contendo metodologia, indicadores, resultados, discussão e limitações.
4. **Seção específica no relatório** sobre a impossibilidade de identificar com segurança reinternações dos mesmos indivíduos utilizando apenas os dados públicos disponíveis.
