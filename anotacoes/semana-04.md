# Anotações — Semana 04 / Etapas 3 e 4 (Business Intelligence, Reprodutibilidade & Relatório Técnico)

> **Como usar este caderno:** Este caderno acompanha a **Semana 4 — Etapas 3 (Power BI) e 4 (Reprodutibilidade, Testes & Relatório Técnico)** conforme [cronograma.md](../cronograma.md).

---

## Metadados da Semana

- **Semana / Etapas:** 04 — Etapa 3 (Business Intelligence) & Etapa 4 (Reprodutibilidade, Testes & Relatório Técnico)
- **Período de estudo:** ____/____/______ a ____/____/______
- **Projeto:** Internações hospitalares por transtornos mentais e comportamentais em crianças e adolescentes (0–17 anos) residentes em Montes Claros (MG) — SIH/SUS (2015–2025)

---

## Checklist de Marcos da Semana 4

- [ ] Construir dashboard no Power BI conectado à base tratada/SQL com filtros obrigatórios (Ano, Sexo, Faixa, CID-10, `IDENT`)
- [ ] Garantir rótulos corretos no Power BI (contagem de AIHs/internações, nunca pacientes únicos) e notas sobre 2025
- [ ] Validar todos os **7 artefatos de reprodutibilidade** (dicionário, regras, config, código, execução, dependências, testes `pytest`)
- [ ] Redigir relatório técnico completo (Introdução, Objetivo, Metodologia, Resultados, Discussão, Limitações e Conclusão)
- [ ] Incluir distinção explícita entre **lesões autoprovocadas** e **tentativas de suicídio**
- [ ] Incluir seção específica sobre a **impossibilidade de rastrear reinternações individuais** apenas com o SIH/SUS público

---

## Registro Técnico da Entrega Final

### 1. Etapa 3 — Dashboard Epidemiológico (Power BI)
- **Arquivo `.pbix`:** 
- **Fonte conectada (CSV tratado em `data/processed/` ou banco SQL):** 
- **Principais medidas DAX criadas:** 
- **Visuais, segmentações e notas metodológicas visíveis no dashboard:** 

### 2. Etapa 4 — Auditoria de Reprodutibilidade (7 Artefatos)
- [ ] `docs/data_dictionary.md` completo e atualizado com o formato observado
- [ ] `docs/transformation_rules.md` alinhado ao código real em `src/transform_clean.py`
- [ ] `config/project_config.yaml` preenchido sem valores `TBD_IN_PILOT`
- [ ] Código organizado em `src/` e `sql/`
- [ ] `README.md` com instruções de execução testadas do zero
- [ ] `requirements.txt` atualizado
- [ ] `pytest -v` passando integralmente em `tests/test_data_quality.py`

### 3. Estrutura do Relatório Técnico
- [ ] **Introdução:** contextualização do tema em Montes Claros (MG) e relevância em saúde pública
- [ ] **Objetivo:** alinhado ao recorte 0–17 anos, `MUNIC_RES` e série disponível
- [ ] **Metodologia:** SIH/SUS, pipeline Python + Pandas, modelagem SQL, faixas etárias, CID-10 e `IDENT`
- [ ] **Resultados:** tabelas e gráficos fiéis aos dados analisados
- [ ] **Discussão:** interpretação cautelosa sem nexo causal + distinção lesões autoprovocadas vs. tentativas de suicídio
- [ ] **Limitações (seção obrigatória sobre reinternações):** ausência de ID individual, distinção internações × AIHs × pacientes e oportunidade futura com bases vinculadas autorizadas
- [ ] **Conclusão:** compatível exclusivamente com os dados analisados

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

## Revisão Final do Projeto

- **Todos os produtos finais e critérios de reprodutibilidade foram validados?**
  - 
