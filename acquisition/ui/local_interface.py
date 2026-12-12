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
from src.extract_pilot import load_config

CONFIG_PATH = Path("config/project_config.yaml")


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

    tab_pilot, tab_manual, tab_download, tab_coverage, tab_full, tab_history = st.tabs(
        [
            "🚀 Pilot Extraction & Validation",
            "📥 Mode 1 · Manual DBC Import",
            "🌐 Mode 2 · Controlled Pilot Download",
            "📅 Temporal Coverage (2015–2025)",
            "🔒 Mode 3 · Full Extraction (Locked)",
            "📜 Execution History & Report",
        ]
    )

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
                            dashboard_paths=(Path("PAINEL_ESTUDOS.html"), Path("index.html")),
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
                        if result.get("dashboard_sync"):
                            st.info(
                                "Harness Demo HTML updated automatically: "
                                + ", ".join(f"`{p}`" for p in result["dashboard_sync"])
                            )
                    except Exception as exc:
                        st.error(f"Pilot execution failed: {exc}")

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
        st.subheader("Mode 3 — Full Historical Extraction (2015–2025)")
        st.warning(
            "LOCKED BY SAFETY POLICY: Full-period extraction remains DISABLED until a real pilot "
            "extraction is completed, validated, and explicitly approved."
        )
        if st.button("Attempt Full Extraction (Safety Check)"):
            try:
                run_full_extraction(CONFIG_PATH)
            except (PermissionError, NotImplementedError) as exc:
                st.error(str(exc))

    with tab_history:
        st.subheader("Execution History (`logs/execution_history.jsonl`)")
        if st.button("🔄 Sync Harness Demo HTML (`PAINEL_ESTUDOS.html` & `index.html`)"):
            try:
                sync_res = sync_dashboard_from_latest(
                    config_path=CONFIG_PATH,
                    logs_dir=logs_dir,
                    html_paths=(Path("PAINEL_ESTUDOS.html"), Path("index.html")),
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

        report_file = Path("docs/pilot_extraction_report.md")
        if report_file.exists():
            st.subheader("Latest Pilot Extraction Report (`docs/pilot_extraction_report.md`)")
            st.markdown(report_file.read_text(encoding="utf-8"))
