"""Streamlit local graphical interface for HEALTH DATA ACQUISITION MANAGER.

Invokes the exact same shared services in `acquisition.services` as `acquisition.cli`.
"""

import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from acquisition.services.acquisition_service import (
    MODE_MANUAL,
    MODE_PILOT_DOWNLOAD,
    build_rd_filename,
    check_remote_availability,
    download_pilot_competency,
    run_annual_cohort_extraction,
    run_full_extraction,
    run_pilot_extraction,
)
from acquisition.services.coverage_checker import build_coverage_matrix
from acquisition.services.dashboard_sync import sync_dashboard_from_latest
from acquisition.services.file_manager import (
    find_interrupted_executions,
    import_manual_dbc,
    list_raw_dbc_files,
    read_execution_history,
)
from src.annual_analytics import load_annual_analytics_from_disk
from src.epidemiological_analytics import build_epidemiological_analytics, export_plausibility_audit_artifacts
from src.extract_pilot import load_config
from src.sql_warehouse import build_sql_warehouse
from core.bronze import ingest_dbc_to_neutral_bronze, ingest_repository_series_to_bronze
from core.protocol_gate import execute_menu_especial_gate, prepare_menu_especial_preview, read_gate_history
from studies.registry import STUDY_REGISTRY, get_study_runner, get_study_spec

CONFIG_PATH = Path("config/project_config.yaml")


def _render_epidemiological_summary(ep: dict, key_prefix: str = "ep") -> None:
    """Render Chapter V x Age, Secondary Cap. V, X60-X84, and DIAS_PERM metrics inside Streamlit."""
    if not ep:
        st.info("Epidemiological expansion data unavailable for this execution yet.")
        return
    cv = ep.get("chapter_v_by_age", {})
    sec = ep.get("secondary_chapter_v", {})
    sh = ep.get("self_harm_x60_x84", {})
    los = ep.get("length_of_stay", {})
    rec = ep.get("reconciliation", {})
    cohorts = los.get("cohorts", {})
    capv_los = cohorts.get("principal_chapter_v", {})
    all_los = cohorts.get("all_accepted_aihs", {})

    st.subheader("Epidemiological Expansion — Chapter V × Age, Secondary Cap. V, X60–X84 & DIAS_PERM")
    k1, k2, k3, k4, k5 = st.columns(5)
    k1.metric("Accepted AIHs", rec.get("total_accepted_aihs", ep.get("total_accepted_aihs", 0)))
    k2.metric("Principal Cap. V (F00–F99)", cv.get("total_chapter_v_primary_aihs", 0))
    k3.metric("Secondary Cap. V (non-primary)", sec.get("secondary_chapter_v_aih_count", 0))
    k4.metric("Self-Harm X60–X84 (Groups A–C)", sh.get("total_self_harm_aihs", 0))
    k5.metric(
        "Cap. V Mean LOS (vs All)",
        f"{capv_los.get('mean_days', 'N/A')}d",
        delta=f"All: {all_los.get('mean_days', 'N/A')}d",
        delta_color="off",
    )

    sub_rows = []
    for sub in cv.get("subgroups", []):
        row = {"Subgroup (DIAG_PRINC)": sub.get("labelEn")}
        for age in sub.get("ages", []):
            row[age.get("ageEn", "")] = age.get("count", 0)
        row["Total"] = sub.get("total", 0)
        row["% of Cap. V"] = f"{sub.get('pctOfChapterV', 0):.1f}%"
        sub_rows.append(row)
    if sub_rows:
        st.markdown("**1. CID-10 Chapter V × Normalized Age Group (`COD_IDADE`)**")
        st.dataframe(pd.DataFrame(sub_rows), use_container_width=True, key=f"{key_prefix}_cv_age")

    st.caption(
        f"Secondary schema columns inspected (`DIAGSEC1..9`, `CID_*`): {len(sec.get('schema_columns_inspected', []))} · "
        f"Non-primary non-Cap. V with secondary ICD: {sec.get('secondary_non_chapter_v_count', 0)} · "
        f"No secondary ICD: {sec.get('no_secondary_recorded_count', 0)} · "
        f"Reconciliation consistent: `{rec.get('reconciliation_consistent', True)}`"
    )

    los_rows = []
    for item in los.get("by_chapter_v_subgroup", []):
        los_rows.append(
            {
                "Cohort / Subgroup": item.get("labelEn"),
                "AIHs": item.get("aih_count", 0),
                "Valid LOS": item.get("valid_los_count", 0),
                "Total Days": item.get("total_days", 0),
                "Mean Days": item.get("mean_days") if item.get("mean_days") is not None else "N/A",
                "Median Days": item.get("median_days") if item.get("median_days") is not None else "N/A",
                "Min–Max": f"{item['min_days']}–{item['max_days']}" if item.get("min_days") is not None else "N/A",
                "Std Dev": item.get("std_days") if item.get("std_days") is not None else "N/A",
            }
        )
    for key_c in ("principal_chapter_v", "secondary_chapter_v", "any_chapter_v_unique", "all_accepted_aihs"):
        c_item = cohorts.get(key_c)
        if c_item:
            los_rows.append(
                {
                    "Cohort / Subgroup": c_item.get("labelEn"),
                    "AIHs": c_item.get("aih_count", 0),
                    "Valid LOS": c_item.get("valid_los_count", 0),
                    "Total Days": c_item.get("total_days", 0),
                    "Mean Days": c_item.get("mean_days") if c_item.get("mean_days") is not None else "N/A",
                    "Median Days": c_item.get("median_days") if c_item.get("median_days") is not None else "N/A",
                    "Min–Max": f"{c_item['min_days']}–{c_item['max_days']}" if c_item.get("min_days") is not None else "N/A",
                    "Std Dev": c_item.get("std_days") if c_item.get("std_days") is not None else "N/A",
                }
            )
    if los_rows:
        st.markdown("**2. Length of Stay (`DIAS_PERM`) Summary**")
        st.dataframe(pd.DataFrame(los_rows), use_container_width=True, key=f"{key_prefix}_los")

    plaus = ep.get("clinical_plausibility") or {}
    surv = ep.get("secondary_surveillance") or {}
    cc = (sh.get("cross_check") or {})
    if plaus:
        sens = plaus.get("sensitivity_summary") or {}
        st.markdown("**3. Clinical-Age Plausibility Audit & Secondary Surveillance (`DIAGSEC1..9`)**")
        p1, p2, p3, p4 = st.columns(4)
        p1.metric("Flagged Alerts", plaus.get("total_flagged_count", 0), f"{plaus.get('anomaly_count', 0)} HIGH · {plaus.get('review_required_count', 0)} REVIEW")
        p2.metric("Cap. V (Raw → Plausible)", f"{sens.get('chapter_v_raw', 0)} → {sens.get('chapter_v_plausible_only', 0)}")
        y_tot = ((surv.get("undetermined_intent_y10_y34") or {}).get("total_aihs", 0))
        t_tot = ((surv.get("drug_poisoning_t36_t50") or {}).get("total_aihs", 0))
        p3.metric("Undetermined Y10–Y34", y_tot)
        p4.metric("Drug Poisoning T36–T50", t_tot)
        st.caption(
            f"Bidirectional X60–X84 × F00–F99 check — Via 1 (Cap.V→X): {cc.get('via1_primary_capv_with_secondary_x60_x84', 0)} · "
            f"Via 2 (Non-Cap.V→X+F): {cc.get('via2_non_capv_primary_with_x60_x84_and_capv_secondary', 0)} · "
            f"Partition consistent: `{cc.get('recheck_partition_consistent', True)}`"
        )
        if plaus.get("flagged_records"):
            st.dataframe(
                pd.DataFrame(plaus["flagged_records"])[["alertId", "flag", "competency", "ageStratum", "diagPrinc", "espec", "diasPerm", "ruleId"]],
                use_container_width=True,
                key=f"{key_prefix}_plaus_alerts",
            )


def render_app() -> None:
    """Render the local Health Data Acquisition Manager Streamlit application."""
    st.set_page_config(
        page_title="HEALTH DATA ACQUISITION MANAGER — SIH/SUS",
        page_icon="🏥",
        layout="wide",
    )

    cfg = load_config(CONFIG_PATH)
    acq_cfg = cfg.get("acquisition", {})
    raw_dir = Path(acq_cfg.get("raw_dir", "data/raw/sihsus"))
    logs_dir = Path(acq_cfg.get("logs_dir", "logs"))
    ftp_host = acq_cfg.get("official_ftp_host", "ftp.datasus.gov.br")
    ftp_dir = acq_cfg.get("official_ftp_dir", "/dissemin/publicos/SIHSUS/200801_/Dados")

    st.title("🏥 HEALTH DATA ACQUISITION MANAGER")
    st.caption(
        "Integrated Extraction Harness · SIH/SUS (DATASUS → Python + Pandas → SQL → Power BI)"
    )

    with st.sidebar:
        st.subheader("Project Scope")
        st.markdown(
            f"- **Territory:** {cfg['project']['territory']}\n"
            f"- **Target age:** {cfg['scope']['age_min']}–{cfg['scope']['age_max']} years\n"
            f"- **Period:** {cfg['scope']['period_start_year']}–{cfg['scope']['period_end_year']}\n"
            f"- **Raw DBC folder:** `{raw_dir}`\n"
            f"- **Mode 3 (Full 2015–2025):** `{'ENABLED' if acq_cfg.get('full_extraction_enabled') else 'LOCKED'}`"
        )

    tab_annual, tab_menu_especial, tab_pilot, tab_manual, tab_download, tab_coverage, tab_full, tab_history = st.tabs(
        [
            "📆 Annual 12-Month Cohort & Chart (2024)",
            "🧭 Menu Especial (Revisar e Prosseguir · 0–17y)",
            "🚀 Pilot Extraction & Validation",
            "📥 Mode 1 · Manual DBC Import",
            "🌐 Mode 2 · Controlled Pilot Download",
            "📅 Temporal Coverage (2015–2025)",
            "🚀 Mode 3 · Full 2015–2025 & SQL/BI",
            "📜 Execution History & Report",
        ]
    )

    with tab_menu_especial:
        st.subheader("🧭 Menu Especial — Neutral Bronze Gate & Isolated 0–17 Studies")
        st.caption(
            "Barreira 1 (PEDIATRIC_ENVELOPE_0_17) & Barreira 5 (MENU_ESPECIAL_GATE_BARRIER): "
            "Reuse the SAME 2015–2025 raw DBC repository (`data/raw/sihsus/`) across Mental Health, "
            "Scorpionism, and COVID-19 (0–17 years strictly) without duplicate files."
        )
        raw_dbcs_me = list_raw_dbc_files(raw_dir)
        me_scope = st.radio(
            "Step 1 · Raw Repository Filter Scope (same raw_dir, zero duplicate downloads)",
            [
                "Single DBC file (Pilot)",
                "Reference Year (12 months from raw_dir)",
                f"Full 2015–2025 Repository ({len(raw_dbcs_me)} DBCs in raw_dir)",
            ],
            horizontal=True,
            key="me_repo_scope",
        )
        me_col1, me_col2 = st.columns([2, 2])
        selected_dbc_me = me_col1.selectbox(
            "Source DBC (when using Single DBC scope)",
            [p.as_posix() for p in raw_dbcs_me] if raw_dbcs_me else ["(no .dbc found in raw_dir)"],
            key="me_dbc",
        )
        selected_study_me = me_col2.selectbox(
            "Isolated Study Path (0–17 years strictly)",
            list(STUDY_REGISTRY.keys()),
            format_func=lambda sid: get_study_spec(sid).title_en,
            key="me_study",
        )
        if me_scope.startswith("Single"):
            bronze_pq_default = Path("data/bronze") / f"{Path(selected_dbc_me).stem.upper()}_bronze.parquet"
        elif me_scope.startswith("Reference"):
            yr_me = int(acq_cfg.get("annual_pilot_year", 2024))
            bronze_pq_default = Path("data/bronze") / f"RD{acq_cfg.get('default_uf', 'MG')}_{yr_me}_{yr_me}_pediatric_bronze.parquet"
        else:
            bronze_pq_default = Path("data/bronze") / f"RD{acq_cfg.get('default_uf', 'MG')}_2015_2025_pediatric_bronze.parquet"

        if st.button("1️⃣ Filter Shared Raw Repository -> Neutral Pediatric Bronze + DuckDB", key="btn_me_bronze"):
            with st.spinner("Scanning shared raw DBC repository with Barreira 1 (0–17 only)..."):
                if me_scope.startswith("Single"):
                    if Path(selected_dbc_me).exists():
                        receipt_b = ingest_dbc_to_neutral_bronze(Path(selected_dbc_me), bronze_dir=Path("data/bronze"))
                        st.session_state["me_bronze_pq"] = receipt_b.bronze_parquet_path
                        st.success(f"Neutral Bronze ready ({receipt_b.raw_row_count:,} raw rows, SHA-256 verified).")
                    else:
                        st.warning("Select a valid local .dbc file first.")
                elif me_scope.startswith("Reference"):
                    yr_me = int(acq_cfg.get("annual_pilot_year", 2024))
                    receipt_b = ingest_repository_series_to_bronze(
                        raw_dir=raw_dir, uf=str(acq_cfg.get("default_uf", "MG")),
                        start_year=yr_me, end_year=yr_me, bronze_dir=Path("data/bronze"),
                    )
                    st.session_state["me_bronze_pq"] = receipt_b.bronze_parquet_path
                    st.success(f"Reused 12 DBCs from raw_dir -> {receipt_b.raw_row_count:,} pediatric 0–17 rows.")
                else:
                    receipt_b = ingest_repository_series_to_bronze(
                        raw_dir=raw_dir, uf=str(acq_cfg.get("default_uf", "MG")),
                        start_year=2015, end_year=2025, bronze_dir=Path("data/bronze"),
                    )
                    st.session_state["me_bronze_pq"] = receipt_b.bronze_parquet_path
                    st.success(f"Reused 132 DBCs from raw_dir -> {receipt_b.raw_row_count:,} pediatric 0–17 rows (2015–2025).")
        active_bronze_pq = Path(st.session_state.get("me_bronze_pq", bronze_pq_default))
        if active_bronze_pq.exists():
            spec_me = get_study_spec(selected_study_me)
            preview_me = prepare_menu_especial_preview(active_bronze_pq, spec_me)
            st.json(preview_me)
            reviewer_note_me = st.text_input(
                "Mandatory Reviewer Justification (logged in logs/menu_especial_gate_history.jsonl)",
                value=f"Reviewed Neutral Bronze -> {selected_study_me} (0–17 only)",
                key="me_note",
            )
            mc1, mc2 = st.columns(2)
            if mc1.button("✅ Revisar e Prosseguir (Execute Study)", type="primary", key="btn_me_proceed"):
                dec = execute_menu_especial_gate(
                    active_bronze_pq,
                    spec=spec_me,
                    action="REVIEW_AND_PROCEED",
                    reviewer_note=reviewer_note_me,
                    runner=get_study_runner(selected_study_me),
                    logs_dir=logs_dir,
                )
                st.success(f"Executed {selected_study_me} cleanly into {dec.output_namespace}")
                st.json(dec.to_dict())
            if mc2.button("🛑 Abortar Após Revisão (Abort Cleanly)", key="btn_me_abort"):
                dec = execute_menu_especial_gate(
                    active_bronze_pq,
                    spec=spec_me,
                    action="ABORT_AFTER_REVIEW",
                    reviewer_note=reviewer_note_me,
                    logs_dir=logs_dir,
                )
                st.warning("Aborted cleanly at Menu Especial before clinical filtering (0 study writes).")
                st.json(dec.to_dict())
        gate_hist = read_gate_history(logs_dir)
        if gate_hist:
            st.markdown("#### Menu Especial Gate History")
            st.dataframe(pd.DataFrame(gate_hist), use_container_width=True)

    with tab_annual:
        st.subheader("12-Month Reference Cohort — Month-by-Month Chart & Annual Highlights")
        c_uf, c_yr, c_dl = st.columns([1, 1, 2])
        ann_uf = c_uf.text_input("UF", value=str(acq_cfg.get("default_uf", "MG")), max_chars=2, key="ann_uf").upper()
        ann_year = int(c_yr.number_input("Reference Year (12 months)", min_value=2015, max_value=2025, value=int(acq_cfg.get("annual_pilot_year", 2024)), step=1, key="ann_year"))
        ann_dl_missing = c_dl.checkbox("Download missing monthly DBCs from official DATASUS FTP", value=False, key="ann_dl")
        if st.button("🔄 Run / Refresh 12-Month Cohort Consolidation", type="primary", key="btn_run_annual"):
            with st.spinner(f"Consolidating {ann_uf}/{ann_year} (Jan–Dec)..."):
                try:
                    run_annual_cohort_extraction(
                        uf=ann_uf,
                        year=ann_year,
                        download_missing=ann_dl_missing,
                        force_reprocess=False,
                        config_path=CONFIG_PATH,
                        dashboard_paths=(Path("index.html"),),
                    )
                    st.success(f"12-month consolidation updated for {ann_uf}/{ann_year} and synced to dashboards!")
                except Exception as exc:
                    st.error(f"Annual consolidation failed: {exc}")

        annual_data = load_annual_analytics_from_disk(
            year=ann_year,
            uf=ann_uf,
            logs_dir=logs_dir,
            validated_dir=Path(acq_cfg.get("validated_dir", "data/validated")),
        )
        hl = annual_data.get("highlights", {})
        rec_a = annual_data.get("reconciliation_annual", {})
        pm_cv = hl.get("peak_month_chapter_v") or {}
        dom_cv = hl.get("dominant_age_group_chapter_v") or {}
        dom_cat = (hl.get("top_in_dominant_age_group_chapter_v") or {}).get("top_category") or {}
        ov_cat = (hl.get("overall_chapter_v_ranking") or {}).get("top_category") or {}

        a1, a2, a3, a4 = st.columns(4)
        a1.metric("Months Validated", f"{annual_data.get('months_validated', 0)}/12", f"0–17 AIHs: {rec_a.get('final_validated', 0):,}")
        a2.metric("Peak Month (Cap. V)", ", ".join(pm_cv.get("tied_months", [])) or "N/A", f"{pm_cv.get('chapter_v_aihs', 0)} AIHs ({pm_cv.get('pct_of_annual_capv', 0)}%)")
        a3.metric("Dominant Age (Cap. V)", dom_cv.get("agePt") or "N/A", f"{dom_cv.get('count', 0)} AIHs ({dom_cat.get('code', '—')}: {dom_cat.get('count', 0)})")
        a4.metric("Top Cap. V Overall", ov_cat.get("code") or "N/A", f"{ov_cat.get('descPt', '')} ({ov_cat.get('count', 0)} · {ov_cat.get('pct', 0)}%)")

        m_df = pd.DataFrame(annual_data.get("monthly_series", []))
        if not m_df.empty:
            chart_choice = st.selectbox(
                "Month-by-Month Metric",
                ["chapter_v_aihs", "depressive_episodes", "accepted_aihs"],
                format_func=lambda k: {
                    "chapter_v_aihs": "Capítulo V Principal (F00–F99)",
                    "depressive_episodes": "Episódios Depressivos (F32–F33)",
                    "accepted_aihs": "Todas as AIHs Pediátricas (0–17)",
                }[k],
                key="ann_chart_metric",
            )
            st.bar_chart(m_df.set_index("competency")[chart_choice])
            st.dataframe(
                m_df[["competency", "shortPt", "status", "raw_rows", "after_munic_res", "accepted_aihs", "chapter_v_aihs", "depressive_episodes", "mean_los_cap_v", "mean_los_all"]],
                use_container_width=True,
                key="ann_month_table",
            )
        rank_df = pd.DataFrame((hl.get("overall_chapter_v_ranking") or {}).get("categories_3char", []))
        if not rank_df.empty:
            st.markdown("**Annual Chapter V ICD-10 Ranking (`DIAG_PRINC`, 3-char categories)**")
            st.dataframe(rank_df, use_container_width=True, key="ann_rank_table")
        if st.button("🔍 Export Local Plausibility Audit CSV & Public Report", key="btn_export_plaus_audit"):
            val_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
            pq_path = val_dir / f"RD{ann_uf}{ann_year:04d}_annual_validated.parquet"
            if pq_path.exists():
                res_aud = export_plausibility_audit_artifacts(
                    pd.read_parquet(pq_path),
                    local_csv_path=val_dir / f"RD{ann_uf}{ann_year:04d}_plausibility_audit.csv",
                    public_md_path=Path(f"docs/clinical_plausibility_audit_{ann_year:04d}.md"),
                    raw_dir=raw_dir,
                )
                st.success(f"Exported {res_aud['total_flagged_count']} flagged records to `{res_aud['local_csv_path']}` and `{res_aud['public_md_path']}`.")
            else:
                st.warning(f"Validated Parquet not found at `{pq_path}`.")
        _render_epidemiological_summary(annual_data.get("epidemiological_annual", {}), key_prefix="annual_cohort")

    with tab_manual:
        st.subheader("Mode 1 — Import Official Local `.dbc` File")
        st.write(
            "Select a `.dbc` file from your computer. The Harness checks `.dbc` integrity, "
            "detects duplicates (SHA-256), copies it into `data/raw/sihsus/`, and preserves the original."
        )
        uploaded = st.file_uploader("Upload local .dbc file", type=["dbc"])
        comp_manual = st.text_input("Competency label (YYYY-MM)", value="2024-01", key="comp_manual")
        if uploaded is not None and st.button("Validate & Import DBC", type="primary"):
            try:
                with tempfile.TemporaryDirectory() as tmpdir:
                    safe_filename = Path(uploaded.name).name
                    tmp_file = Path(tmpdir) / safe_filename
                    tmp_file.write_bytes(uploaded.getbuffer())
                    res = import_manual_dbc(
                        tmp_file,
                        raw_dir=raw_dir,
                        source_origin=f"streamlit_upload:{safe_filename}",
                        competency=comp_manual,
                    )
                if res["status"] == "duplicate":
                    st.warning(f"Duplicate file detected (matches `{res['duplicate_of']}`).")
                else:
                    st.success(f"Imported to `{res['imported_path']}` (SHA-256: `{res['sha256'][:12]}...`).")
                st.json(res)
            except Exception as exc:
                st.error(f"Import failed: {exc}")

    with tab_download:
        st.subheader("Mode 2 — Controlled Single-Competency DATASUS Download")
        st.info(
            "Downloads ONLY one selected UF + competency from the official DATASUS FTP server "
            "after checking availability and verifying byte size."
        )
        col1, col2, col3 = st.columns(3)
        uf = col1.text_input("UF (2 letters)", value=acq_cfg.get("default_uf", "MG"), max_chars=2).upper()
        year = int(col2.number_input("Year", min_value=2015, max_value=2025, value=2024, step=1))
        month = int(col3.number_input("Month", min_value=1, max_value=12, value=1, step=1))

        try:
            target_name = build_rd_filename(uf, year, month)
            st.write(f"Target official file: **`{target_name}`** (`ftp://{ftp_host}{ftp_dir}/{target_name}`)")
        except ValueError as exc:
            st.error(str(exc))
            target_name = None

        c_check, c_dl = st.columns(2)
        if target_name and c_check.button("1. Check Availability on DATASUS"):
            with st.spinner("Checking DATASUS FTP server..."):
                avail = check_remote_availability(uf, year, month, host=ftp_host, directory=ftp_dir)
            if avail["available"]:
                st.success(f"Available: `{avail['filename']}` ({avail['size_bytes']} bytes)")
            else:
                st.error(f"Unavailable or connection error: {avail['error']}")

        if target_name and c_dl.button("2. Download Selected Pilot DBC", type="primary"):
            with st.spinner(f"Downloading {target_name}..."):
                try:
                    dl_res = download_pilot_competency(
                        uf, year, month, raw_dir=raw_dir, host=ftp_host, directory=ftp_dir
                    )
                    st.success(f"File ready at `{dl_res['file_path']}` (status: {dl_res['status']})")
                    st.json(dl_res)
                except Exception as exc:
                    st.error(f"Download failed: {exc}")

    with tab_pilot:
        st.subheader("A. Run Controlled Pilot Extraction & Validation")
        raw_files = list_raw_dbc_files(raw_dir)
        if not raw_files:
            st.warning(
                "No `.dbc` files found in `data/raw/sihsus/` yet. "
                "Use **Mode 1 (Manual DBC Import)** or **Mode 2 (Controlled Pilot Download)** first."
            )
        else:
            options = {f"{item['filename']} ({item['size_bytes']} bytes)": item for item in raw_files}
            selected_label = st.selectbox("Select pilot DBC file in data/raw/sihsus/", list(options.keys()))
            selected_item = options[selected_label]
            comp_run = st.text_input(
                "Competency",
                value=selected_item.get("competency") or "2024-01",
                key="comp_run",
            )
            mode_run = st.selectbox("Recorded Mode", [MODE_MANUAL, MODE_PILOT_DOWNLOAD])
            formats = st.multiselect("Output formats", ["csv", "parquet"], default=["csv", "parquet"])

            st.write(f"- **Source file:** `{selected_item['path']}`")
            st.write("- **Outputs:** `data/processed/` (raw converted) & `data/validated/` (cleaned & rejected trace)")

            if st.button("Execute Pilot Extraction & Validation", type="primary"):
                with st.spinner("Decompressing DBC, transforming, and running validation checks..."):
                    try:
                        result = run_pilot_extraction(
                            Path(selected_item["path"]),
                            competency=comp_run,
                            mode=mode_run,
                            config_path=CONFIG_PATH,
                            output_formats=formats or ("csv",),
                            dashboard_paths=(Path("index.html"),),
                        )
                        val = result["validation"]
                        status = val["status"]
                        if status == "FAILED":
                            st.error(f"Validation status: {status}")
                        elif status == "PASSED_WITH_WARNINGS":
                            st.warning(f"Validation status: {status}")
                        else:
                            st.success(f"Validation status: {status}")

                        m1, m2, m3, m4 = st.columns(4)
                        audit = result["audit"]
                        m1.metric("Raw MG Read", audit.get("raw_rows", 0))
                        m2.metric("Montes Claros (314330)", audit.get("after_munic_res_filter", 0))
                        m3.metric("Validated (0–17)", audit.get("after_date_validation", 0))
                        m4.metric("Rejected in Target MOC", audit.get("rejected_target_municipality", 0))
                        st.caption(
                            f"Reconciliation balanced: {audit.get('reconciliation_balanced')} · "
                            f"Geographic excluded: {audit.get('rejected_stage_1_geography', 0)} · "
                            f"All-stage unique rejected: {audit.get('rejected_rows', 0)}"
                        )

                        if val["errors"]:
                            st.error("Blocking Errors:\n" + "\n".join(f"- {e}" for e in val["errors"]))
                        if val["warnings"]:
                            st.warning("Warnings:\n" + "\n".join(f"- {w}" for w in val["warnings"]))

                        st.subheader("Validation Checks")
                        st.dataframe(pd.DataFrame(val["checks"]), use_container_width=True)
                        ep_exec = result.get("execution", {}).get("epidemiological_analytics")
                        if ep_exec:
                            _render_epidemiological_summary(ep_exec, key_prefix="pilot_run")
                        if result.get("dashboard_sync"):
                            st.info(
                                "Harness Demo HTML updated automatically: "
                                + ", ".join(f"`{p}`" for p in result["dashboard_sync"])
                            )
                    except Exception as exc:
                        st.error(f"Pilot execution failed: {exc}")

        history_now = read_execution_history(logs_dir)
        if history_now:
            latest_ep = history_now[-1].get("epidemiological_analytics")
            if not latest_ep:
                val_parquet = Path(acq_cfg.get("validated_dir", "data/validated")) / f"{Path(history_now[-1].get('source_file', 'RDMG2401')).stem}_validated.parquet"
                if val_parquet.exists():
                    latest_ep = build_epidemiological_analytics(pd.read_parquet(val_parquet))
            if latest_ep:
                with st.expander("📊 Latest Audited Pilot — Epidemiological Expansion (Cap. V × Age, Secondary, X60–X84 & DIAS_PERM)", expanded=True):
                    st.caption(f"Execution: `{history_now[-1].get('execution_id', 'latest')}` · `{history_now[-1].get('competency', '')}`")
                    _render_epidemiological_summary(latest_ep, key_prefix="latest_pilot")

    with tab_coverage:
        st.subheader("Temporal Coverage Matrix (2015–2025)")
        check_remote_cov = st.checkbox("Also query DATASUS FTP directory listing (metadata only)", value=False)
        if st.button("Audit & Refresh Coverage Matrix", type="primary"):
            with st.spinner("Auditing 2015–2025 monthly competencies..."):
                cov_rep = build_coverage_matrix(config_path=CONFIG_PATH, check_remote=check_remote_cov, write_artifacts=True)
        else:
            cov_rep = build_coverage_matrix(config_path=CONFIG_PATH, check_remote=False, write_artifacts=False)
        c1, c2, c3, c4, c5 = st.columns(5)
        cnts = cov_rep["counts"]
        c1.metric("Validated", cnts.get("AVAILABLE_VALIDATED", 0))
        c2.metric("Unvalidated", cnts.get("AVAILABLE_UNVALIDATED", 0))
        c3.metric("Integrity Failed", cnts.get("INTEGRITY_FAILED", 0))
        c4.metric("Missing", cnts.get("MISSING_FILE", 0))
        c5.metric("Pending Check", cnts.get("PENDING_VERIFICATION", 0))
        st.caption(
            f"Scope: {cov_rep['period']} ({cov_rep['uf']}) · {cov_rep['total_competencies']} competencies · "
            f"Full series complete: {cov_rep['full_series_complete']} · Mode 3: {'LOCKED' if cov_rep['mode3_locked'] else 'UNLOCKED'}"
        )
        st.dataframe(pd.DataFrame(cov_rep["entries"]), use_container_width=True)

    with tab_full:
        st.subheader("Mode 3 — Full Historical Extraction (2015–2025) & Stage 2 SQL / Power BI")
        if acq_cfg.get("full_extraction_enabled"):
            st.info(
                "Mode 3 enabled in `config/project_config.yaml`. Running full extraction requires typing the "
                "explicit authorization phrase (`AUTHORIZE_FULL_2015_2025`)."
            )
        else:
            st.warning(
                "LOCKED BY SAFETY POLICY: Full-period extraction remains DISABLED until a real pilot "
                "extraction is completed, validated, and explicitly approved."
            )
        m3_confirm = st.text_input("Confirmation Phrase", value="", key="m3_phrase")
        m3_dl = st.checkbox("Download missing monthly .dbc files from DATASUS FTP", value=False, key="m3_dl")
        if st.button("Execute Mode 3 Historical Series (2015–2025)", type="primary"):
            try:
                res_m3 = run_full_extraction(
                    CONFIG_PATH,
                    confirm_authorized=bool(m3_confirm),
                    confirmation_phrase=m3_confirm,
                    download_missing=m3_dl,
                )
                st.success(
                    f"Mode 3 completed: {res_m3['months_processed_or_reused']} months consolidated! "
                    f"SQL reconciled: {(res_m3.get('warehouse_summary') or {}).get('sql_vs_python_reconciled')}"
                )
            except (PermissionError, NotImplementedError, Exception) as exc:
                st.error(str(exc))

        st.markdown("---")
        st.subheader("Stage 2 SQL Warehouse (SQLite) & Stage 3 Power BI Export")
        if st.button("🗄️ Rebuild SQLite Star Schema & Power BI Export", key="btn_rebuild_wh"):
            val_dir = Path(acq_cfg.get("validated_dir", "data/validated"))
            hist_pq = val_dir / f"RD{acq_cfg.get('default_uf', 'MG')}_2015_2025_validated.parquet"
            ann_pq = val_dir / f"RD{acq_cfg.get('default_uf', 'MG')}{int(acq_cfg.get('annual_pilot_year', 2024))}_annual_validated.parquet"
            src_pq = hist_pq if hist_pq.exists() else ann_pq
            if src_pq.exists():
                wh_res = build_sql_warehouse(
                    pd.read_parquet(src_pq),
                    db_path=Path(acq_cfg.get("warehouse_db", "data/warehouse/sihsus_analytics.db")),
                    export_dir=Path(acq_cfg.get("powerbi_export_dir", "data/warehouse/powerbi_export")),
                    raw_dir=raw_dir,
                )
                st.success(f"SQL Warehouse rebuilt (`SQL == Python: {wh_res['sql_vs_python_reconciled']}`).")
                st.json(wh_res)
            else:
                st.warning(f"No consolidated Parquet found at `{src_pq}`.")

    with tab_history:
        st.subheader("Execution History (`logs/execution_history.jsonl`)")
        if st.button("🔄 Sync Harness Demo HTML (`index.html`)"):
            try:
                sync_res = sync_dashboard_from_latest(
                    config_path=CONFIG_PATH,
                    logs_dir=logs_dir,
                    html_paths=(Path("index.html"),),
                )
                st.success(f"Synced: {', '.join(sync_res['updated_files'])}")
            except Exception as exc:
                st.error(f"Dashboard sync failed: {exc}")
        interrupted = find_interrupted_executions(logs_dir)
        if interrupted:
            st.warning(f"Detected {len(interrupted)} interrupted RUNNING manifest(s) in logs/manifests/.")
        history = read_execution_history(logs_dir)
        if not history:
            st.info("No pilot executions logged yet.")
        else:
            st.dataframe(pd.DataFrame(history), use_container_width=True)
            if history[-1].get("epidemiological_analytics"):
                _render_epidemiological_summary(history[-1]["epidemiological_analytics"], key_prefix="hist_latest")

        report_file = Path("docs/pilot_extraction_report.md")
        if report_file.exists():
            st.subheader("Latest Pilot Extraction Report (`docs/pilot_extraction_report.md`)")
            st.markdown(report_file.read_text(encoding="utf-8"))
