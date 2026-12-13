# Anotações — Semana 01 (Delimitação, Ambiente Reprodutível e Extração-Piloto)

> **Como usar este caderno:** Este caderno acompanha a **Semana 1** conforme [cronograma.md](../cronograma.md) e o visualizador [index.html](../../../index.html). Atualize também [docs/data_dictionary.md](../../data_dictionary.md) e [config/project_config.yaml](../../../config/project_config.yaml).

---

## Metadados da Semana

- **Semana:** 01 — Delimitação, dicionário de dados e extração-piloto
- **Período de estudo:** ____/____/______ a ____/____/______
- **Projeto:** Internações hospitalares por transtornos mentais e comportamentais em crianças e adolescentes (0–17 anos) residentes em Montes Claros (MG) — SIH/SUS (2015–2025)

---

## Checklist de Marcos da Semana 1

- [ ] Estudar a estrutura do SIH/SUS e do portal DATASUS (fluxo das AIHs e arquivos públicos)
- [ ] Comparar TabNet vs. microdados (`RD`/AIH) para confirmar os 10 campos disponíveis
- [ ] Configurar `config/project_config.yaml` (código IBGE de Montes Claros via `MUNIC_RES` e códigos CID-10 oficiais)
- [ ] Validar escopo assistencial: exclusivamente internações hospitalares (sem urgência sem internação)
- [ ] Realizar extração-piloto em `data/raw/` e inspecionar via `python -m src.extract_pilot`
- [ ] Preencher `docs/data_dictionary.md` e registrar decisões técnicas neste caderno

---

## Registro Técnico da Extração

### 1. Fonte e Arquivos Selecionados
- **Sistema / Fonte:** SIH/SUS (DATASUS)
- **Caminho / Ferramenta utilizada (TabNet, Transferência de Arquivos/FTP, PySUS, etc.):** 
- **Formato dos arquivos obtidos em `data/raw/` (`.csv`, `.dbc`, etc.):** 
- **Data da consulta / extração:** ____/____/______

### 2. Período e Cobertura Temporal
- **Período pretendido:** 2015 a 2025
- **Anos/meses efetivamente disponíveis na consulta:** 
- **Status de cobertura de 2025 (completo, parcial até qual mês, ausente):** 
- **Decisão tomada sobre o recorte temporal final:** 

### 3. Filtros e Critérios Configurados (`config/project_config.yaml`)
- **Critério geográfico principal (`MUNIC_RES` — Montes Claros/MG):** Código utilizado = `________`
- **Critério geográfico complementar (`MUNIC_MOV`), se utilizado:** 
- **População-alvo (0 a 17 anos):** Regra de filtro conforme codificação oficial de `IDADE` (incluindo `< 1 ano`) = 
- **Escopo assistencial:** Exclusivamente internações hospitalares — confirmado? [ ] Sim [ ] A verificar
- **Códigos CID-10 selecionados (conferidos em fonte oficial):**
  - Transtornos mentais e comportamentais: 
  - Transtornos do humor: 
  - Episódios depressivos: 
  - Lesões autoprovocadas: 
  - Fonte oficial consultada para a CID-10: 

---

## Verificação dos 10 Campos na Extração-Piloto (`docs/data_dictionary.md`)

| Campo | Disponível no arquivo? (Sim/Não) | Significado / Codificação verificada | Observações / Limitações encontradas |
| --- | --- | --- | --- |
| `MUNIC_RES` | | | |
| `MUNIC_MOV` | | | |
| `DIAG_PRINC` | | | |
| `SEXO` | | | |
| `IDADE` | | | |
| `DT_INTER` | | | |
| `DT_SAIDA` | | | |
| `DIAS_PERM` | | | |
| `VAL_TOT` | | | |
| `IDENT` | | | |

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
- **Limitações ou pendências para a Semana 2 (Python + Pandas):**
  - 
- **Arquivos/evidências gerados na semana:**
  - 
