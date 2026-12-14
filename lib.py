"""Shared data loading and display helpers for the AIGC Human-Judgment Dataset Explorer."""
import json
from pathlib import Path

import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent / "data" / "datasets.json"
CODE_LABEL = {"Y": "Reported", "P": "Partial", "N": "Not reported", None: "n/a"}
CODE_ICON = {"Y": "🟢", "P": "🟡", "N": "⚪", None: "–"}
ACCESS_ICON = {"public": "🟢 public", "partial": "🟡 partial", "on request": "🟡 on request",
               "not released": "🔴 not released"}


@st.cache_data
def load():
    raw = json.loads(DATA.read_text(encoding="utf-8"))
    return raw["meta"], raw["datasets"]


def by_name():
    _, ds = load()
    return {d["name"]: d for d in ds}


def table(datasets):
    """Flat table for listing and sorting."""
    rows = []
    for d in datasets:
        rows.append({
            "Dataset": d["name"] + (" (retracted)" if d["retracted"] else "") + (" (new)" if d.get("post_survey") else ""),
            "Modality": d["modality"].capitalize(),
            "Task": d["task"],
            "Released": d["release_date"],
            "Judged items": d["n_items_num"],
            "Raters": d["n_subjects_num"],
            "Method": d["method"],
            "Setting": d["setting"],
            "Access": ACCESS_ICON.get(d["access"], d["access"] or "–"),
            "Raw answers": CODE_ICON.get(d["checklist"].get("raw_answers_released")),
            "Completeness": d["completeness"],
        })
    return pd.DataFrame(rows)


def table_config():
    return {
        "Judged items": st.column_config.NumberColumn(format="localized", help="Generated items that received human judgments"),
        "Raters": st.column_config.NumberColumn(format="localized", help="Number of raters (None: not disclosed)"),
        "Released": st.column_config.TextColumn(help="Date of the first public version (usually arXiv v1)"),
        "Completeness": st.column_config.ProgressColumn(
            "Reporting", min_value=0, max_value=100, format="%d%%",
            help="Share of the survey's reporting checklist items that the publication reports (partial = half)"),
        "Raw answers": st.column_config.TextColumn(help="Per-rater answers released: 🟢 yes, 🟡 partly, ⚪ no"),
    }


def fmt(v, empty="not disclosed"):
    if v in (None, "", "ND", "-"):
        return empty
    return str(v)


def bullet_list(items, empty="none recorded"):
    return "\n".join(f"- {x}" for x in items) if items else f"_{empty}_"
