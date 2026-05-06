from __future__ import annotations

import streamlit as st


def metric_card(label: str, value: object, help_text: str | None = None) -> None:
    st.metric(label, value if value not in (None, "") else "-")
    if help_text:
        st.caption(help_text)


def status_badge(text: str, tone: str = "neutral") -> str:
    colors = {
        "neutral": ("#f2f4f7", "#344054"),
        "danger": ("#fee4e2", "#b42318"),
        "warning": ("#fef0c7", "#b54708"),
        "success": ("#dcfae6", "#067647"),
    }
    bg, fg = colors.get(tone, colors["neutral"])
    return (
        f"<span style='display:inline-block;padding:0.18rem 0.45rem;border-radius:999px;"
        f"background:{bg};color:{fg};font-size:0.78rem;font-weight:700'>{text}</span>"
    )
