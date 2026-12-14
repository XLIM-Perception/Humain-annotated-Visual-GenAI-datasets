import streamlit as st

from lib import load

st.set_page_config(page_title="Glossary", page_icon="📖", layout="wide")
meta, ds = load()
st.title("📖 Glossary")

st.subheader("Fields")
st.markdown(
    "- **Judged items**: generated images or videos that received human judgments (not the total generated).\n"
    "- **Released**: date of the first public version of the dataset paper (usually arXiv v1).\n"
    "- **Granularity**: *coarse* = one overall judgment per item; *fine* = several dimensions or local annotations.\n"
    "- **Access**: *public* = data and judgments downloadable; *partial* = only part (e.g. scores without images, "
    "or a subset); *on request*; *not released*.\n"
    "- **Reporting completeness**: share of the applicable checklist items below that the publication reports "
    "(partial counts half; 17 items for images, 18 for videos).\n"
    "- **Not disclosed**: the publication and repository do not give the value."
)

c1, c2 = st.columns(2)
with c1:
    st.subheader("Judgment methods")
    st.markdown("\n".join(f"- **{v}** ({k})" for k, v in meta["methods"].items()))
with c2:
    st.subheader("Annotation settings")
    st.markdown("\n".join(f"- **{v}**" for v in meta["settings"].values()))

st.subheader("Constructs")
st.markdown("Dataset authors use hundreds of names for what raters judge. The survey merges them into constructs; "
            "a dataset's own names are shown on its page.")
st.markdown(" · ".join(meta["constructs"]))

st.subheader("Reporting checklist items")
for k, label in meta["items"].items():
    st.markdown(f"**{label}** ({meta['item_groups'][k]}). {meta['item_definitions'][k]}")
