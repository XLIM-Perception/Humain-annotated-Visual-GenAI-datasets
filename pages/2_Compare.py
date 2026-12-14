import pandas as pd
import streamlit as st

from lib import ACCESS_ICON, CODE_ICON, fmt, load

st.set_page_config(page_title="Compare datasets", page_icon="⚖️", layout="wide")
meta, ds = load()
st.title("⚖️ Compare datasets")

names = [d["name"] for d in ds if not d["retracted"]]
preset = [n for n in st.query_params.get("datasets", "").split(",") if n in names][:4]
picked = st.multiselect("Choose two to four datasets", names, default=preset, max_selections=4)
st.query_params["datasets"] = ",".join(picked)
if len(picked) < 2:
    st.info("Select at least two datasets.")
    st.stop()

sel = [next(d for d in ds if d["name"] == n) for n in picked]
fields = [
    ("Modality", lambda d: d["modality"].capitalize()), ("Task", lambda d: d["task"]),
    ("Released", lambda d: fmt(d["release_date"], "unknown")), ("Venue", lambda d: d["venue"]),
    ("Prompts", lambda d: fmt(d["n_prompts"])), ("Judged items", lambda d: fmt(d["n_items"])),
    ("Generative models", lambda d: fmt(d["n_models"])),
    ("Method", lambda d: ", ".join(d["method_components"]) or fmt(d["method"])),
    ("Granularity", lambda d: fmt(d["granularity"])), ("Setting", lambda d: fmt(d["setting"])),
    ("Raters", lambda d: fmt(d["n_subjects"])), ("Constructs judged", lambda d: ", ".join(d["constructs"])),
    ("Access", lambda d: ACCESS_ICON.get(d["access"], fmt(d["access"], "unknown"))),
    ("License", lambda d: fmt(d["license"], "not stated")),
    ("Reporting completeness", lambda d: ("not coded" if d.get("post_survey") else "–") if d["completeness"] is None else f"{d['completeness']}%"),
]
st.dataframe(pd.DataFrame({d["name"]: [f(d) for _, f in fields] for d in sel}, index=[f for f, _ in fields]),
             use_container_width=True)

st.subheader("Reporting checklist")
st.caption("🟢 reported · 🟡 partially · ⚪ not reported · – not applicable")
st.dataframe(pd.DataFrame({d["name"]: ["not coded" if d.get("post_survey") else CODE_ICON[d["checklist"].get(k)] for k in meta["items"]] for d in sel},
                          index=list(meta["items"].values())), use_container_width=True)

st.subheader("Before reusing")
for d in sel:
    st.markdown(f"**{d['name']}.** {d['caveat'] or '_no note_'}")
