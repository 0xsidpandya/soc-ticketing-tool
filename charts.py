from __future__ import annotations

import pandas as pd

try:
    import plotly.express as px
except ImportError:  # The app still loads and requirements.txt declares Plotly.
    px = None

PALETTE = ["#b7c9d6", "#e6cbb3", "#d9d9d9", "#8aa4b2", "#c48f65", "#8f8f8f"]


def _empty(df: pd.DataFrame, column: str) -> bool:
    return df.empty or column not in df.columns


def incidents_by(df: pd.DataFrame, column: str, title: str):
    if px is None or _empty(df, column):
        return None
    counts = df[column].fillna("Unknown").replace("", "Unknown").value_counts().reset_index()
    counts.columns = [column, "count"]
    return px.bar(counts, x=column, y="count", title=title, color=column, color_discrete_sequence=PALETTE)


def trend(df: pd.DataFrame, date_column: str, value_column: str | None, title: str):
    if px is None or _empty(df, date_column):
        return None
    work = df.copy()
    work["_date"] = pd.to_datetime(work[date_column], errors="coerce").dt.date
    work = work.dropna(subset=["_date"])
    if work.empty:
        return None
    if value_column and value_column in work.columns:
        grouped = work.groupby("_date", as_index=False)[value_column].mean()
        return px.line(grouped, x="_date", y=value_column, markers=True, title=title, color_discrete_sequence=PALETTE)
    grouped = work.groupby("_date", as_index=False).size()
    return px.line(grouped, x="_date", y="size", markers=True, title=title, color_discrete_sequence=PALETTE)


def analyst_workload(df: pd.DataFrame):
    if px is None or _empty(df, "assigned_to"):
        return None
    work = df.copy()
    work["assigned_to"] = work["assigned_to"].fillna("Unassigned").replace("", "Unassigned")
    counts = work.groupby(["assigned_to", "status"], as_index=False).size()
    return px.bar(
        counts,
        x="assigned_to",
        y="size",
        color="status",
        title="Analyst Workload",
        color_discrete_sequence=PALETTE,
    )
