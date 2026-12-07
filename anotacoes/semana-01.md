# Anotações — Semana 01 (Delimitação e Extração dos Dados)

> **Como usar este caderno:** Este caderno acompanha a **Semana 1**. As semanas seguintes já possuem cadernos próprios adaptados em [semana-02.md](./semana-02.md), [semana-03.md](./semana-03.md) e [semana-04.md](./semana-04.md), alinhados a [cronograma.md](../cronograma.md) e ao visualizador [PAINEL_ESTUDOS.html](../PAINEL_ESTUDOS.html).

---

## Metadados da Semana

- **Semana:** 01 — Delimitação e extração dos dados
- **Período de estudo:** ____/____/______ a ____/____/______
- **Projeto:** Internações hospitalares por transtornos mentais e comportamentais em crianças e adolescentes (0–17 anos) residentes em Montes Claros (MG) — SIH/SUS (2015–2025)

---

## Checklist de Marcos da Semana 1

- [ ] Conhecer a estrutura do SIH/SUS e do portal DATASUS
- [ ] Identificar as tabelas e os formatos de arquivo adequados para a pesquisa
- [ ] Planejar a extração dos registros de residentes em Montes Claros (`MUNIC_RES`)
- [ ] Conferir os códigos CID-10 de interesse em fontes oficiais
- [ ] Verificar a disponibilidade dos campos necessários e a cobertura temporal (incluindo 2025)
- [ ] Realizar uma extração-piloto antes de consolidar toda a série histórica

---

## Registro Técnico da Extração

### 1. Fonte e Arquivos Selecionados
- **Sistema / Fonte:** SIH/SUS (DATASUS)
- **Caminho / Ferramenta utilizada (ex.: TabNet, Transferência de Arquivos/FTP, outro):** 
- **Formato dos arquivos obtidos (`.csv`, `.dbc`, `.xlsx`, etc.):** 
- **Data da consulta / extração:** ____/____/______

### 2. Período e Cobertura Temporal
- **Período pretendido:** 2015 a 2025
- **Anos/meses efetivamente disponíveis na consulta:** 
- **Status de cobertura do ano de 2025 (completo, parcial até qual mês, ausente):** 
- **Decisão tomada sobre o recorte temporal final:** 

### 3. Filtros e Critérios Planejados / Aplicados
- **Critério geográfico principal (`MUNIC_RES` — Montes Claros/MG):** Código utilizado = `________`
- **Critério geográfico complementar (`MUNIC_MOV`), se utilizado:** 
- **População-alvo (0 a 17 anos):** Regra de filtro aplicada conforme codificação de `IDADE` = 
- **Escopo assistencial:** Exclusivamente internações hospitalares (sem urgência sem internação) — confirmado? [ ] Sim [ ] A verificar
- **Códigos CID-10 selecionados (conferidos em fonte oficial):**
  - Transtornos mentais e comportamentais: 
  - Transtornos do humor: 
  - Episódios depressivos: 
  - Lesões autoprovocadas: 
  - Fonte oficial consultada para a CID-10: 

---

## Verificação dos Campos na Extração

> Conferir na documentação técnica oficial do SIH/SUS e nos arquivos da extração-piloto antes de presumir disponibilidade ou formato.

| Campo | Disponível no arquivo? (Sim/Não) | Significado / Codificação verificada na documentação | Observações / Limitações encontradas |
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

## Extração-Piloto, Problemas Encontrados e Validações

- **Recorte escolhido para a extração-piloto (ex.: 1 ano ou alguns meses de Montes Claros):** 
- **Problemas encontrados (codificação, campos ausentes, formatos de data/idade, limites de download, etc.):**
  - 
- **Validações realizadas (ex.: conferência do código de Montes Claros, verificação de `IDENT`, checagem de unidades de `IDADE` para menores de 1 ano):**
  - 
- **Decisões técnicas definidas para a consolidação da série e para a Semana 2:**
  - 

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
- **Quais limitações ou pendências técnicas precisam seguir para a próxima semana?**
  - 
- **Arquivos/evidências gerados na semana (ex.: arquivo da extração-piloto):**
  - 
