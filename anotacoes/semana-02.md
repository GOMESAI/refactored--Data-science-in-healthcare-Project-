# Anotações — Semana 02 / Etapa 1 (Data Engineering & Data Quality com Python + Pandas)

> **Como usar este caderno:** Este caderno acompanha a **Semana 2 — Etapa 1 (Prioridade máxima)** conforme [cronograma.md](../cronograma.md). Preserve sempre os arquivos brutos intactos em `data/raw/` e registre as regras em [docs/transformation_rules.md](../docs/transformation_rules.md).

---

## Metadados da Semana

- **Semana / Etapa:** 02 — Etapa 1: Data Engineering / Data Quality (Python + Pandas + Pytest)
- **Período de estudo:** ____/____/______ a ____/____/______
- **Projeto:** Internações hospitalares por transtornos mentais e comportamentais em crianças e adolescentes (0–17 anos) residentes em Montes Claros (MG) — SIH/SUS (2015–2025)

---

## Checklist de Marcos da Semana 2

- [ ] Implementar ingestão em `src/transform_clean.py` conferindo separadores e encoding
- [ ] Padronizar variáveis (`DT_INTER`, `DT_SAIDA`, `MUNIC_RES`, `SEXO`, `IDADE`, `DIAG_PRINC`) via Python + Pandas
- [ ] Auditar ausentes, inconsistências (`DT_SAIDA < DT_INTER`) e sinalizar `IDENT` em `src/quality_checks.py`
- [ ] Aplicar filtro estrito para **0 a 17 anos** e exclusivamente internações hospitalares
- [ ] Criar as **5 faixas etárias** e os **4 grupos CID-10** configurados em `config/project_config.yaml`
- [ ] Documentar todas as regras e exclusões em `docs/transformation_rules.md`
- [ ] Validar o pipeline com testes automatizados (`pytest -v` em `tests/test_data_quality.py`)

---

## Registro Técnico do Pipeline ETL (`src/transform_clean.py`)

### 1. Ingestão e Integridade da Base
- **Arquivo de origem em `data/raw/` (preservado intacto):** 
- **Arquivo limpo gerado em `data/processed/`:** 
- **Codificação / separador utilizado no `pd.read_csv`:** 
- **Contagem de auditoria (`raw_rows` → `after_munic_res` → `after_age_0_17` → `after_date_validation`):** 

### 2. Regras de Padronização e Qualidade (`docs/transformation_rules.md`)
- **Datas (`DT_INTER`, `DT_SAIDA`):** Formato de entrada e inconsistências excluídas = 
- **Município (`MUNIC_RES` / `MUNIC_MOV`):** Regra aplicada = 
- **Valores ausentes ou inválidos identificados:** 
- **Registros de continuação (`IDENT`) sinalizados:** 
- **Resultado dos testes (`pytest -v`):** 

### 3. Regras de Categorização Criadas

#### Faixas Etárias (0 a 17 anos)
| Faixa Etária | Regra aplicada em `IDADE_ANOS` | Contagem após filtro | Observações |
| --- | --- | --- | --- |
| `< 1 year` (Menores de 1 ano) | | | |
| `1 to 4 years` (1 a 4 anos) | | | |
| `5 to 9 years` (5 a 9 anos) | | | |
| `10 to 14 years` (10 a 14 anos) | | | |
| `15 to 17 years` (15 a 17 anos) | | | |

#### Grupos de Diagnósticos (`DIAG_PRINC` — CID-10)
| Grupo Diagnóstico | Prefixos/Códigos CID-10 | Contagem após filtro | Observações |
| --- | --- | --- | --- |
| Transtornos mentais e comportamentais | | | |
| Transtornos do humor | | | |
| Episódios depressivos | | | |
| Lesões autoprovocadas | | | |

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
- **Limitações ou pendências para a Semana 3 (Modelagem & SQL):**
  - 
- **Arquivos/evidências gerados na semana:**
  - 
