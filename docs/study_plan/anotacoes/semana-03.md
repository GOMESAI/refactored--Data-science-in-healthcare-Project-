# Anotações — Semana 03 / Etapa 2 (Modelagem de Dados & Análise Epidemiológica em SQL)

> **Como usar este caderno:** Este caderno acompanha a **Semana 3 — Etapa 2 (Modelagem de Dados & SQL)** conforme [cronograma.md](../cronograma.md), usando [sql/schema.sql](../../../sql/schema.sql) e [sql/epidemiological_queries.sql](../../../sql/epidemiological_queries.sql). Toda leitura quantitativa deve respeitar os limites do SIH/SUS (contagem de AIHs/internações, nunca pacientes únicos).

---

## Metadados da Semana

- **Semana / Etapa:** 03 — Etapa 2: Modelagem Relacional, Consultas SQL e Análise Epidemiológica
- **Período de estudo:** ____/____/______ a ____/____/______
- **Projeto:** Internações hospitalares por transtornos mentais e comportamentais em crianças e adolescentes (0–17 anos) residentes em Montes Claros (MG) — SIH/SUS (2015–2025)

---

## Checklist de Marcos da Semana 3

- [ ] Estruturar e documentar o modelo relacional em `sql/schema.sql` (fato + dimensões)
- [ ] Carregar a base limpa de `data/processed/` para o banco SQL e validar chaves/relacionamentos
- [ ] Executar consultas em `sql/epidemiological_queries.sql`: frequência anual (observando 2025)
- [ ] Comparar registros por sexo e pelas 5 faixas etárias via SQL
- [ ] Identificar diagnósticos (`DIAG_PRINC`) mais frequentes e analisar `DIAS_PERM` / `VAL_TOT` (se consistentes)
- [ ] Investigar continuidade de AIH via `IDENT` sem confundir continuações com novas internações
- [ ] Consolidar sínteses e ressalvas metodológicas neste caderno

---

## Registro Técnico da Modelagem e Consultas SQL

### 1. Modelagem de Dados (`sql/schema.sql`)
- **Banco / SGBD utilizado (ex.: SQLite, DuckDB, PostgreSQL):** 
- **Tabelas fato e dimensão implementadas:** 
- **Integridade referencial e restrições (`CHECK`) verificadas:** 

### 2. Resultados das Consultas SQL (`sql/epidemiological_queries.sql`)
- **Série anual e status de cobertura de 2025:** 
- **Perfil por sexo e 5 faixas etárias (`<1`, `1–4`, `5–9`, `10–14`, `15–17`):** 
- **Diagnósticos mais frequentes (`DIAG_PRINC`) e grupos CID-10:** 
- **Análise de `DIAS_PERM` e `VAL_TOT` (disponibilidade e consistência):** 

### 3. Investigação do Campo `IDENT`
- **Distribuição dos códigos encontrados de `IDENT`:** 
- **Diferença entre total de AIHs/registros e internações iniciais/normais:** 
- **Notas de cautela para o Power BI e relatório (lesões autoprovocadas ≠ tentativa de suicídio):** 

---

## Registro Diário

### Dia 1
- **Data:** ____/____
- **O que estudei / executei:** 
- **Fonte ou arquivo consultado:** 
- **Dúvidas / pontos para verificar:** 

### Dia 2
- **Data:** ____/____
- **O que estudei / executei:** 
- **Fonte ou arquivo consultado:** 
- **Dúvidas / pontos para verificar:** 

### Dia 3
- **Data:** ____/____
- **O que estudei / executei:** 
- **Fonte ou arquivo consultado:** 
- **Dúvidas / pontos para verificar:** 

### Dia 4
- **Data:** ____/____
- **O que estudei / executei:** 
- **Fonte ou arquivo consultado:** 
- **Dúvidas / pontos para verificar:** 

### Dia 5
- **Data:** ____/____
- **O que estudei / executei:** 
- **Fonte ou arquivo consultado:** 
- **Dúvidas / pontos para verificar:** 

### Dia 6
- **Data:** ____/____
- **O que estudei / executei:** 
- **Fonte ou arquivo consultado:** 
- **Dúvidas / pontos para verificar:** 

### Dia 7
- **Data:** ____/____
- **O que estudei / executei:** 
- **Fonte ou arquivo consultado:** 
- **Dúvidas / pontos para verificar:** 

---

## Revisão e Retrospectiva Semanal

- **O que foi validado com segurança nesta semana?**
  - 
- **Pontos de atenção para o Power BI e Relatório na Semana 4:**
  - 
- **Arquivos/evidências gerados na semana:**
  - 
