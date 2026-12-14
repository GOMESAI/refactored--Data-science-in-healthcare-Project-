# Matriz de Integração de 15 Fluxos, Inventário & Consolidação Científica (`v4.1.0`)

**Auditoria Multidisciplinar · Branch Isolada `v4.1.0-audit-privacy-semantic`**  
**Princípio:** Classificação honesta entre o que está **Funcionando / Integrado**, **Parcial / Em Construção** e **Planejado / Proposto**.

---

## 1. Matriz de Integração do Ecossistema (15 Fluxos)

| # | Fluxo / Componente | Origem → Destino | Status Verificado | Evidência Real |
| :-: | :--- | :--- | :---: | :--- |
| 1 | Aquisição Manual `.dbc` (Modo 1) | `acquisition/services/file_manager.py` → `data/raw/` | **INTEGRADO** | Hash SHA-256 + idempotência anti-duplicidade. |
| 2 | Piloto & Coorte Anual Controlada (Modo 2) | `acquisition/services/acquisition_service.py` → `src/` | **INTEGRADO** | `RDMG2401` (`407`) e `2024` 12m (`5.281` AIHs) validados. |
| 3 | Série Histórica Completa `2015–2025` (Modo 3) | `acquisition/cli.py --confirm AUTHORIZE_FULL_2015_2025` | **INTEGRADO (GATE CLI)** | `132/132` meses (`46.134` AIHs); confirmação explícita na CLI preservada. |
| 4 | Normalização Etária & Recorte Territorial | `src/extract_pilot.py` + `src/transform_clean.py` | **INTEGRADO** | `MUNIC_RES=314330`, `COD_IDADE` `0–17` em 5 faixas. |
| 5 | Validação de Datas & Reconciliação | `src/validate_data.py` | **INTEGRADO** | Reconciliação exata por etapas (`14.308.588` → `46.134`). |
| 6 | Expansão Epidemiológica & Vigilância | `src/epidemiological_analytics.py` | **INTEGRADO** | Cap. V, `X60–X84`, `Y10–Y34`, `T36–T50`, `DIAS_PERM`, fatorial. |
| 7 | **Semântica CID-10 (11 Blocos) & `F01`** | `src/cid10_semantic.py` → `epidemiological_analytics.py` | **INTEGRADO (`v4.1`)** | `715` Cap. V, `4` faixas, `17` `F012` (`2024: 9`), SIGTAP cruzado. |
| 8 | **Proteção de Privacidade Infantil `<5`** | `src/privacy_filter.py` → `dashboard_sync.py` → `index.html` | **INTEGRADO (`v4.1`)** | Zero `N_AIH`/`NASC`/`nascYm`/`CNES` público; supressão primária e complementar `<5`. |
| 9 | Warehouse SQLite Star Schema | `src/sql_warehouse.py` → `data/warehouse/sihsus_analytics.db` | **INTEGRADO** | `SQL == Python` (`10/10` queries) + `14` exportações LGPD zero-PII. |
| 10 | Pacote Semântico Power BI | `bi/` (`DAX`, `Power Query M`, `theme`) | **PARCIAL (`SPEC PRONTA`)** | Scripts e guia prontos; montagem visual `.pbix` no Power BI Desktop planejada. |
| 11 | Interface Local Streamlit | `acquisition/app.py` / `acquisition/ui/local_interface.py` | **INTEGRADO (LOCAL)** | Reutiliza serviços compartilhados; sem duplicação de regra. |
| 12 | **Workspace Web & Sandbox Operacional 9 Etapas** | `index.html` + `assets/js/*.js` | **INTEGRADO (`v4.1`)** | Painel estático bilíngue; Sandbox rotulado como simulação sintética. |
| 13 | Inventário Auditável & Segurança | `src/audit_inventory.py` + `security_guard.py` | **INTEGRADO (`v4.1`)** | `manifests/auditable_files_inventory.json` + `security-audit`. |
| 14 | Reinternação Longitudinal de Pacientes | Bases `RD*.dbc` sem chave de usuário | **BLOQUEADO POR METODOLOGIA** | `IDENT='1'` (`100%`), `unique_patients_identifiable=False`. |
| 15 | Publicação / Merge Automático em `main` | Branch isolada `v4.1.0-audit-privacy-semantic` | **PENDENTE DE REVISÃO HUMANA** | Nenhuma alteração aplicada em `main`; aguardando aprovação final do autor. |

---

## 2. Consolidação Científica & Classificação de Propostas Futuras

* **P0 (Obrigatório nesta Auditoria — Concluído):** Remoção total de `nascYm`, `cnes`, `procRea` e arrays individuais da camada pública (`index.html`, `docs/*.md`); supressão `<5`; matriz semântica 11 blocos + auditoria `F01`.
* **P1 (Recomendado Pós-Merge):** Montagem visual do arquivo `.pbix` no Power BI Desktop conectando os Parquets gerados em `data/warehouse/powerbi_export/` com aplicação idêntica de supressão `<5` em tabelas públicas.
* **P2 (Estratégico / Pesquisa Clínica):** Submissão de nota metodológica sobre codificação `F012` / `F068` em adolescentes à gestão local de auditoria hospitalar / Comitê de Ética (sem exposição institucional).
* **P3 (Opcional Futuro):** Linkage probabilístico/determinístico de internações apenas mediante projeto aprovado em CEP/CONEP e ambiente seguro restrito.
