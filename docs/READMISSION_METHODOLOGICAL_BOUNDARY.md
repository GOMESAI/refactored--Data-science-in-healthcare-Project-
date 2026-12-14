# Limite Metodológico Formal: Taxas Individuais de Reinternação (`AIH ≠ Paciente`)

**Status:** **ENCERRADO COMO LIMITE METODOLÓGICO ESTRUTURAL DOS MICRODADOS PÚBLICOS `RD*.dbc`** *(não se trata de pendência operacional ou falha de programação).*  
**Referências Normativas:** `DATASUS IT_SIHSUS_1603.pdf` · `LGPD (Lei 13.709/2018 Art. 14)` · `ECA Digital (Lei 15.211/2025)` · `Resolução CNS 466/2012 (CEP/CONEP)`.

---

## 1. Declaração em Português (PT-BR)

As **taxas individuais de reinternação** (ex.: proporção de pacientes únicos reinternados em 30, 90 ou 365 dias) são **permanentemente não computáveis** a partir dos microdados públicos reduzidos (`RD*.dbc`) do SIH/SUS pelos seguintes fundamentos empíricos, técnicos e ético-legais:

1. **Unidade de registro administrativa (`N_AIH` ≠ Pessoa):** Cada linha de `RD*.dbc` representa uma Autorização de Internação Hospitalar faturada. Na série validada `2015–2025` de Montes Claros/MG (`0–17` anos), todas as **`46.134` AIHs** têm `N_AIH` único, **`100%`** com `IDENT = '1'` (`AIH inicial`), **`0`** registros de continuação (`IDENT = '5'`) e **`0`** `SEQ_AIH5 != '000'`.
2. **Ausência de identificador longitudinal público:** O Ministério da Saúde remove CPF e Cartão Nacional de Saúde (`CNS`) antes da publicação das tabelas `RD`. Sem chave persistente de paciente, duas AIHs distintas de `F32` em meses diferentes podem pertencer à mesma adolescente ou a duas pessoas diferentes.
3. **Proibição ética e legal de quase-linkage probabilístico em menores:** Tentar reconstruir identidades por cruzamento de data de nascimento (`NASC`) + sexo (`SEXO`) + município (`MUNIC_RES = 314330`) introduz viés de homônimos/gêmeos e viola o princípio de proteção integral e prevenção de reidentificação de crianças e adolescentes (**LGPD Art. 14** e **ECA Digital Lei 15.211/2025**).
4. **Critérios obrigatórios para estudos longitudinais futuros:** Caso o projeto evolua para vínculo institucional com autorização formal de Comitê de Ética em Pesquisa (**CEP/CONEP**), base identificada/pseudonimizada restrita (`CNS` tokenizado com sal criptográfico em ambiente fechado) e aprovação da gestão SUS, o modelo relacional já conta com a especificação de prontidão [`sql/future_readmission_linkage_spec.sql`](../sql/future_readmission_linkage_spec.sql).

---

## 2. Formal Methodological Statement (EN)

**Individual patient readmission rates** (e.g., 30/90/365-day repeat hospitalization per child) are **methodologically non-computable** from public `SIH/SUS Reduced AIH (RD*.dbc)` microdata:

* **Administrative Billing Unit (`AIH != Patient`):** All **`46,134`** validated pediatric AIHs (`2015–2025`, Montes Claros/MG) carry distinct `N_AIH` keys (`IDENT = '1'`, `IDENT = '5': 0`, `SEQ_AIH5 != '000': 0`), without any public longitudinal patient identifier.
* **Prohibition of Probabilistic Quasi-Linkage (`LGPD Art. 14` / `ECA Digital`):** Inferring patient identity from birth date + sex + single municipality creates false linkage collisions and creates child re-identification risk.
* **Future Longitudinal Readiness:** Any future cohort study must operate strictly under **CEP/CONEP** ethics approval inside an authorized restricted environment using a salted `authorized_patient_token`, via the non-executed specification in [`sql/future_readmission_linkage_spec.sql`](../sql/future_readmission_linkage_spec.sql).
