"""Axis II — Centralized Child & Adolescent Privacy Filter (LGPD, ECA, Lei 15.211/2025, Lei 15.352/2026, CD/ANPD 1/2023)."""

from copy import deepcopy
import re
from typing import Any, Dict, List, Optional, Sequence

PRIVACY_FILTER_VERSION = "1.0.0"
SMALL_CELL_THRESHOLD = 5

LEGAL_BASIS_REFERENCES: List[str] = [
    "LGPD (Lei 13.709/2018) — Arts. 7, 11, 12 e 14 (melhor interesse & proteção especial de dados de saúde infantojuvenis)",
    "ECA (Lei 8.069/1990) — Proteção integral à criança e ao adolescente",
    "ECA Digital (Lei 15.211/2025) — Privacy by design e proibição de exposição/perfilamento de menores",
    "Lei 15.352/2026 — ANPD como agência reguladora fiscalizadora da proteção de dados de menores",
    "Enunciado CD/ANPD nº 1/2023 — Hipóteses dos Arts. 7º/11 condicionadas ao melhor interesse no caso concreto",
    "DATASUS / Ministério da Saúde — Microdados RD sem identificação direta, sujeitos a risco de reidentificação indireta",
]

DIRECT_OR_QUASI_PII_KEYS = (
    "N_AIH",
    "nAih",
    "NASC",
    "nascYm",
    "CEP",
    "CPF_AUT",
    "CNES",
    "cnes",
    "procRea",
    "PROC_REA",
    "githubAuditUrl",
    "localCliCommand",
)


def make_cell(count: int, threshold: int = SMALL_CELL_THRESHOLD, force_complementary: bool = False) -> Dict[str, Any]:
    """Format a public cell cleanly with small-cell or complementary suppression."""
    val = int(count)
    if (0 < val < threshold) or (force_complementary and val > 0):
        return {
            "count": None,
            "display": f"<{threshold}",
            "suppressed": True,
            "suppressionReason": "complementary" if (force_complementary and val >= threshold) else "small_cell",
        }
    return {
        "count": val,
        "display": str(val),
        "suppressed": False,
        "suppressionReason": None,
    }


def apply_complementary_suppression_row(
    counts: Sequence[int],
    threshold: int = SMALL_CELL_THRESHOLD,
) -> List[Dict[str, Any]]:
    """Suppress cells 1 <= c < threshold and add complementary suppression if only 1 cell is suppressed."""
    vals = [int(c) for c in counts]
    primary_idxs = [i for i, v in enumerate(vals) if 0 < v < threshold]
    comp_idxs = set()
    if len(primary_idxs) == 1:
        # Suppress next smallest positive cell so subtracted inference from row total is blocked
        candidates = [(v, i) for i, v in enumerate(vals) if i not in primary_idxs and v > 0]
        if candidates:
            candidates.sort(key=lambda x: (x[0], x[1]))
            comp_idxs.add(candidates[0][1])

    out: List[Dict[str, Any]] = []
    for i, v in enumerate(vals):
        out.append(make_cell(v, threshold=threshold, force_complementary=(i in comp_idxs)))
    return out


def _apply_matrix_suppression(
    rows: List[Dict[str, Any]],
    col_keys: Sequence[str],
    threshold: int = SMALL_CELL_THRESHOLD,
) -> List[Dict[str, Any]]:
    """Apply row and column complementary small-cell suppression across a 2D public contingency table."""
    if not rows:
        return []

    n_rows = len(rows)
    n_cols = len(col_keys)
    grid: List[List[int]] = [[int(r.get(k, 0) or 0) for k in col_keys] for r in rows]
    suppressed = [[(0 < grid[ri][ci] < threshold) for ci in range(n_cols)] for ri in range(n_rows)]

    # Iterative row & column complementary suppression
    changed = True
    while changed:
        changed = False
        for ri in range(n_rows):
            sup_cols = [ci for ci in range(n_cols) if suppressed[ri][ci]]
            if len(sup_cols) == 1:
                candidates = [(grid[ri][ci], ci) for ci in range(n_cols) if not suppressed[ri][ci] and grid[ri][ci] > 0]
                if candidates:
                    candidates.sort()
                    suppressed[ri][candidates[0][1]] = True
                    changed = True
        for ci in range(n_cols):
            sup_rows = [ri for ri in range(n_rows) if suppressed[ri][ci]]
            if len(sup_rows) == 1:
                candidates = [(grid[ri][ci], ri) for ri in range(n_rows) if not suppressed[ri][ci] and grid[ri][ci] > 0]
                if candidates:
                    candidates.sort()
                    suppressed[candidates[0][1]][ci] = True
                    changed = True

    masked_rows: List[Dict[str, Any]] = []
    for ri, orig in enumerate(rows):
        new_r = dict(orig)
        cells: Dict[str, Dict[str, Any]] = {}
        for ci, ck in enumerate(col_keys):
            v = grid[ri][ci]
            is_prim = 0 < v < threshold
            is_sup = suppressed[ri][ci]
            cells[ck] = make_cell(v, threshold=threshold, force_complementary=(is_sup and not is_prim))
        new_r["public_cells"] = cells
        masked_rows.append(new_r)
    return masked_rows


def _sanitize_epidemio_block(ep: Optional[Dict[str, Any]], threshold: int = SMALL_CELL_THRESHOLD) -> Optional[Dict[str, Any]]:
    """Strip row-level child/adolescent records & quasi-identifiers; idempotent across nested sync calls."""
    if not isinstance(ep, dict):
        return None
    out = deepcopy(ep)

    # 1. Strip ALL individual row-level arrays from public payload
    out["research_explorer_records"] = []
    out["research_explorer_redacted_for_privacy"] = True

    if isinstance(out.get("clinical_plausibility"), dict):
        pl = out["clinical_plausibility"]
        # Idempotent guard: only rebuild rule_summary_public when flagged_records is still populated or summary missing
        raw_flagged = pl.get("flagged_records") or []
        if raw_flagged or not isinstance(pl.get("rule_summary_public"), list):
            flagged_cnt = int(pl.get("total_flagged_count", len(raw_flagged)))
            rule_counts: Dict[str, Dict[str, Any]] = {}
            for rec in raw_flagged:
                rid = str(rec.get("ruleId") or "OTHER")
                entry = rule_counts.setdefault(rid, {"ruleId": rid, "flag": rec.get("flag"), "count": 0})
                entry["count"] += 1
            pl["rule_summary_public"] = [
                {**v, **make_cell(v["count"], threshold=threshold)}
                for v in sorted(rule_counts.values(), key=lambda x: -x["count"])
            ]
            pl["flagged_records_count_preserved"] = flagged_cnt
        pl["flagged_records"] = []

    if isinstance(out.get("secondary_chapter_v"), dict):
        out["secondary_chapter_v"]["detail_rows"] = []
    if isinstance(out.get("self_harm_x60_x84"), dict):
        out["self_harm_x60_x84"]["detail_rows"] = []
    if isinstance(out.get("secondary_surveillance"), dict):
        surv = out["secondary_surveillance"]
        if isinstance(surv.get("undetermined_intent_y10_y34"), dict):
            surv["undetermined_intent_y10_y34"]["detail_rows"] = []
        if isinstance(surv.get("drug_poisoning_t36_t50"), dict):
            surv["drug_poisoning_t36_t50"]["detail_rows"] = []

    # 2. Small-cell suppression across Chapter V x Age subgroups
    cv = out.get("chapter_v_by_age")
    if isinstance(cv, dict) and isinstance(cv.get("subgroups"), list):
        age_keys = ["< 1 year", "1 to 4 years", "5 to 9 years", "10 to 14 years", "15 to 17 years"]
        flat_rows = []
        for sg in cv["subgroups"]:
            row_d = {"subgroupKey": sg.get("subgroupKey")}
            for cell in sg.get("ages") or []:
                row_d[cell["ageEn"]] = int(cell.get("count", 0))
            flat_rows.append(row_d)
        masked_sg = _apply_matrix_suppression(flat_rows, age_keys, threshold=threshold)
        for sg, m_r in zip(cv["subgroups"], masked_sg):
            p_cells = m_r["public_cells"]
            for cell in sg.get("ages") or []:
                ak = cell["ageEn"]
                mc = p_cells.get(ak, {})
                cell["publicCount"] = mc.get("count")
                cell["display"] = mc.get("display", str(cell.get("count", 0)))
                cell["suppressed"] = bool(mc.get("suppressed", False))

    # 3. Small-cell + complementary suppression on cid10_semantic matrices (idempotent)
    sem = out.get("cid10_semantic")
    if isinstance(sem, dict):
        if isinstance(sem.get("blocks_summary"), list) and not sem.get("_privacy_masked"):
            age_bands = ["0-4", "5-9", "10-14", "15-17"]
            age_rows = [{"block": b["block"], **{k: int(v or 0) for k, v in (b.get("ages") or {}).items()}} for b in sem["blocks_summary"]]
            masked_blocks = _apply_matrix_suppression(age_rows, age_bands, threshold=threshold)
            for b, mb in zip(sem["blocks_summary"], masked_blocks):
                b["public_age_cells"] = mb["public_cells"]
                for ab in age_bands:
                    if b["public_age_cells"].get(ab, {}).get("suppressed") and isinstance(b.get("ages"), dict):
                        b["ages"][ab] = None
                ptot = make_cell(int(b.get("total", 0) or 0), threshold=threshold)
                b["public_total"] = ptot
                if ptot.get("suppressed"):
                    b["total"] = None
        if isinstance(sem.get("plausibility_by_block"), list) and not sem.get("_privacy_masked"):
            lvl_cols = ["COMPATIVEL", "ATIPICO", "INCONSISTENCIA_PROVAVEL"]
            masked_pl = _apply_matrix_suppression(sem["plausibility_by_block"], lvl_cols, threshold=threshold)
            for orig_r, mp in zip(sem["plausibility_by_block"], masked_pl):
                orig_r["public_cells"] = mp["public_cells"]
                for lvl in lvl_cols:
                    if orig_r["public_cells"].get(lvl, {}).get("suppressed"):
                        orig_r[lvl] = None
                ptot = make_cell(int(orig_r.get("total", 0) or 0), threshold=threshold)
                orig_r["public_total"] = ptot
                if ptot.get("suppressed"):
                    orig_r["total"] = None
        if isinstance(sem.get("cooccurrence"), dict) and not sem.get("_privacy_masked"):
            cooc = sem["cooccurrence"]
            p_capv_sec = make_cell(int(cooc.get("cap_v_with_any_secondary", 0) or 0), threshold=threshold)
            cooc["public_cap_v_with_any_secondary"] = p_capv_sec
            if p_capv_sec.get("suppressed"):
                cooc["cap_v_with_any_secondary"] = None
            if isinstance(cooc.get("cap_v_secondary_pairs"), list):
                for pair in cooc["cap_v_secondary_pairs"]:
                    pc = make_cell(int(pair.get("count", 0) or 0), threshold=threshold)
                    pair["public_cell"] = pc
                    if pc.get("suppressed"):
                        pair["count"] = None
        if isinstance(sem.get("f01_audit"), dict) and not sem.get("_privacy_masked"):
            # Ensure zero CNES IDs / year small cells exposed if < threshold
            f01 = sem["f01_audit"]
            f01["f01_single_establishment_anonymized"] = bool(f01.get("f01_single_cnes_concentration"))
            f01.pop("f01_cnes_list", None)
            if isinstance(f01.get("f01_by_year"), dict):
                f01["public_f01_by_year"] = {k: make_cell(int(v or 0), threshold=threshold) for k, v in f01["f01_by_year"].items()}
                f01["f01_by_year"] = {k: (None if f01["public_f01_by_year"][k]["suppressed"] else v) for k, v in f01["f01_by_year"].items()}
            if isinstance(f01.get("f01_procedures"), dict):
                f01["public_f01_procedures"] = {k: make_cell(int(v or 0), threshold=threshold) for k, v in f01["f01_procedures"].items()}
                f01["f01_procedures"] = {k: (None if f01["public_f01_procedures"][k]["suppressed"] else v) for k, v in f01["f01_procedures"].items()}
            for mkey in ("f01_sex_counts", "f01_espec_counts"):
                if isinstance(f01.get(mkey), dict):
                    f01[mkey] = {k: (None if (0 < int(v or 0) < threshold) else v) for k, v in f01[mkey].items()}
            p_f00 = make_cell(int(f01.get("f00_f03_total", 0) or 0), threshold=threshold)
            f01["public_f00_f03_total"] = p_f00
            if p_f00.get("suppressed"):
                f01["f00_f03_total"] = None
        sem["_privacy_masked"] = True

    # 4. Strip raw hospital CNES codes & mask <5 unit counts in factorial ward_specialty_and_network (idempotent)
    fp = out.get("factorial_profile")
    if isinstance(fp, dict):
        for net_key in ("ward_specialty_and_network", "care_network"):
            cn = fp.get(net_key)
            if isinstance(cn, dict) and isinstance(cn.get("chapter_v_top_cnes"), list):
                anon_list = []
                for idx, item in enumerate(cn["chapter_v_top_cnes"]):
                    if "unit_label" in item:
                        anon_list.append(item)
                        continue
                    cell = make_cell(int(item.get("count", 0) or 0), threshold=threshold)
                    anon_list.append(
                        {
                            "unit_label": f"ESTABLISHMENT_{idx + 1:02d}",
                            "display": cell["display"],
                            "suppressed": cell["suppressed"],
                            "count": cell["count"],
                            "pct": None if cell["suppressed"] else item.get("pct"),
                        }
                    )
                cn["chapter_v_top_cnes"] = anon_list

    return out


def apply_public_privacy_filter(snapshot: Dict[str, Any], threshold: int = SMALL_CELL_THRESHOLD) -> Dict[str, Any]:
    """Apply centralized Privacy Filter to an assembled dashboard snapshot before public HTML sync."""
    pub = deepcopy(snapshot)
    pub["epidemiological_analytics"] = _sanitize_epidemio_block(pub.get("epidemiological_analytics"), threshold=threshold)

    if isinstance(pub.get("annual_analytics"), dict):
        ann = pub["annual_analytics"]
        ann["epidemiological_annual"] = _sanitize_epidemio_block(ann.get("epidemiological_annual"), threshold=threshold)
        if isinstance(ann.get("monthly_series"), list):
            for mo in ann["monthly_series"]:
                if isinstance(mo.get("chapter_v_aihs"), int) and 0 < mo["chapter_v_aihs"] < threshold:
                    mo["chapter_v_display"] = f"<{threshold}"
                if isinstance(mo.get("depressive_episodes"), int) and 0 < mo["depressive_episodes"] < threshold:
                    mo["depressive_display"] = f"<{threshold}"

    if isinstance(pub.get("historical_analytics"), dict):
        hist = pub["historical_analytics"]
        hist["epidemiological_historical"] = _sanitize_epidemio_block(
            hist.get("epidemiological_historical"), threshold=threshold
        )

    pub["privacy_governance"] = {
        "privacy_filter_version": PRIVACY_FILTER_VERSION,
        "environment": "PUBLIC_AGGREGATED",
        "internal_audit_environment": "LOCAL_RESTRICTED (data/validated/, data/warehouse/, logs/)",
        "small_cell_threshold": threshold,
        "complementary_suppression": True,
        "row_level_stripped": True,
        "quasi_identifiers_removed": ["N_AIH", "NASC", "nascYm", "CEP", "CPF_AUT", "CNES", "PROC_REA"],
        "legal_basis": LEGAL_BASIS_REFERENCES,
    }
    return pub


def audit_public_artifact_privacy(text: str) -> List[Dict[str, str]]:
    """Verify public HTML/Markdown/JSON contains zero leaked individual identifiers or row-level snapshots."""
    findings: List[Dict[str, str]] = []
    if re.search(r'"nascYm"\s*:\s*"\d{4}-\d{2}"', text):
        findings.append({"code": "PRIV_QUASI_NASC_YM", "detail": "Row-level masked birth month 'nascYm' detected in public artifact."})
    if re.search(r'"cnes"\s*:\s*"\d{5,7}"', text):
        findings.append({"code": "PRIV_QUASI_CNES", "detail": "Raw hospital CNES code attached to public record payload."})
    if re.search(r'"recordRef"\s*:\s*"EX-\d+"', text):
        findings.append({"code": "PRIV_ROW_EXPLORER", "detail": "Individual row-level research explorer record detected in public HTML."})
    if re.search(r"\b31(?:1[5-9]|2[0-5])\d{9}\b", text):
        findings.append({"code": "PRIV_DIRECT_NAIH", "detail": "13-digit N_AIH pattern detected in public artifact."})
    if re.search(r"\|\s*`COBRANCA`\s*/\s*`CNES`\s*\|", text):
        findings.append({"code": "PRIV_MD_CNES_ROW", "detail": "Individual COBRANCA/CNES record table detected in public Markdown."})
    return findings


def enforce_anti_quasi_id_gate(
    public_text_or_payload: Any,
    df_candidate: Any = None,
    quasi_cols: Sequence[str] = ("competency", "dt_inter", "dt_saida", "idade_anos", "sex_code", "diag_princ", "cnes_code"),
    threshold: int = SMALL_CELL_THRESHOLD,
) -> Dict[str, Any]:
    """PRIVACY_SHIELD_BARRIER: Fail closed if public artifact leaks quasi-IDs or k<5 row-level classes."""
    import json

    text = (
        public_text_or_payload
        if isinstance(public_text_or_payload, str)
        else json.dumps(public_text_or_payload, ensure_ascii=False)
    )
    findings = audit_public_artifact_privacy(text)
    if findings:
        raise PermissionError(f"PRIVACY_SHIELD_BARRIER blocked public artifact: {findings}")

    k_stats: Dict[str, Any] = {"checked_dataframe": False, "min_k": None, "lt_threshold_rows": 0}
    if df_candidate is not None and len(df_candidate) > 0:
        avail = [c for c in quasi_cols if c in df_candidate.columns]
        if avail:
            sizes = df_candidate.groupby(avail, dropna=False).size()
            lt_rows = int(sizes[sizes < threshold].sum())
            min_k = int(sizes.min())
            k_stats = {"checked_dataframe": True, "min_k": min_k, "lt_threshold_rows": lt_rows, "quasi_cols": avail}
            if lt_rows > 0:
                raise PermissionError(
                    f"PRIVACY_SHIELD_BARRIER blocked public row-level table export: "
                    f"{lt_rows} rows fall in equivalence classes with k < {threshold} (min_k={min_k})."
                )
    return {"passed": True, "findings": [], "k_anonymity": k_stats}
