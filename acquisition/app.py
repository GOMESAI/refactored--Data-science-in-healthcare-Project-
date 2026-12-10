"""Local Streamlit entry point for the Health Data Acquisition Manager.

Run from the repository root in PowerShell:
    streamlit run acquisition/app.py
"""

from acquisition.ui.local_interface import render_app

if __name__ == "__main__":
    render_app()
