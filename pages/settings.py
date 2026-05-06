from __future__ import annotations

from pathlib import Path

import streamlit as st

import database as db
from migration.migrate_excel import DEFAULT_SHEET_NAME, migrate_excel, preview_workbook

DEFAULT_TRACKER_PATH = ""


def render() -> None:
    st.title("Settings")
    st.caption("Database setup, historical migration, and lightweight platform configuration.")
    db.init_db()

    st.markdown("### Database")
    st.code(str(db.DB_PATH))

    st.markdown("### Historical Migration")
    sheet_name = st.text_input("Sheet Name", value=DEFAULT_SHEET_NAME)
    path_text = st.text_input("Workbook Path", value=DEFAULT_TRACKER_PATH, placeholder=r"C:\path\to\activity_tracker.xlsx")
    uploaded = st.file_uploader("Or upload tracker workbook", type=["xlsx"])

    source_path = Path(path_text) if path_text else None
    if uploaded is not None:
        temp_path = Path("exports") / uploaded.name
        temp_path.write_bytes(uploaded.getbuffer())
        source_path = temp_path

    c1, c2 = st.columns(2)
    if c1.button("Preview Workbook", use_container_width=True):
        if source_path is None:
            st.error("Provide a workbook path or upload a workbook first.")
            return
        try:
            st.dataframe(preview_workbook(source_path, sheet_name), use_container_width=True)
        except Exception as exc:
            st.error(f"Preview failed: {exc}")

    if c2.button("Run Migration", use_container_width=True):
        if source_path is None:
            st.error("Provide a workbook path or upload a workbook first.")
            return
        report = migrate_excel(source_path, sheet_name)
        data = report.as_dict()
        if data["errors"]:
            st.warning("Migration completed with warnings.")
        else:
            st.success("Migration completed.")
        st.json(data)

    st.markdown("### Future Integration Hooks")
    st.write("Prepared extension points: ELK ingestion, Outlook email dispatch, authentication, RBAC, audit logging, and webhooks.")
