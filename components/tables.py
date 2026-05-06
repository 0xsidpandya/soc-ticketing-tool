from __future__ import annotations

import io
from datetime import datetime

import pandas as pd
import streamlit as st


DEFAULT_COLUMNS = [
    "incident_id",
    "alert_title",
    "severity",
    "status",
    "assigned_to",
    "sla_status",
    "followup_required",
    "alert_detected",
    "aging_days",
    "mtta_hours",
    "mttresolve_hours",
]


def incident_table(df: pd.DataFrame, key: str, columns: list[str] | None = None, height: int = 440) -> None:
    if df.empty:
        st.info("No incidents match the current view.")
        return
    columns = [column for column in (columns or DEFAULT_COLUMNS) if column in df.columns]
    st.dataframe(df[columns], use_container_width=True, height=height, hide_index=True, key=key)


def dataframe_to_excel_bytes(df: pd.DataFrame, sheet_name: str = "Incidents") -> bytes:
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name=sheet_name[:31], index=False)
    return output.getvalue()


def export_buttons(df: pd.DataFrame, base_name: str) -> None:
    if df.empty:
        return
    stamp = datetime.now().strftime("%Y%m%d_%H%M")
    c1, c2 = st.columns([1, 1])
    c1.download_button(
        "Export Excel",
        dataframe_to_excel_bytes(df),
        file_name=f"{base_name}_{stamp}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        use_container_width=True,
    )
    c2.download_button(
        "Export CSV",
        df.to_csv(index=False).encode("utf-8"),
        file_name=f"{base_name}_{stamp}.csv",
        mime="text/csv",
        use_container_width=True,
    )
