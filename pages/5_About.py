import streamlit as st

from lib import load

st.set_page_config(page_title="About", page_icon="ℹ️", layout="centered")
meta, ds = load()
st.title("ℹ️ About")

st.markdown(
    "This explorer accompanies the survey *Subjective Assessment of AI-Generated Visual Content: A Systematic "
    "Survey* by Ahmed Ibrahim, Abderrezzaq Sendjasni and Mohamed-Chaker Larabi (CNRS, Univ. Poitiers, XLIM, "
    "UMR 7252, France). It lists every dataset reviewed in the survey with the information extracted from its "
    "publication and official repository."
)
st.subheader("How the data was collected")
st.markdown(
    f"{meta['snapshot']}. Each dataset was read in full (main text, appendix, supplementary material) and coded "
    "against a checklist of reporting items covering the generated content, the human-study protocol, the raters, "
    "and the released data. Values are taken as reported; *not disclosed* means the sources do not give them."
)
st.subheader("How to cite")
# TODO(authors): add venue, year and DOI once published.
st.code("A. Ibrahim, A. Sendjasni, M.-C. Larabi. Subjective Assessment of AI-Generated Visual Content: "
        "A Systematic Survey. (venue, year, DOI to be added)", language=None)
st.subheader("Team and contact")
st.markdown("ICONES team, XLIM, University of Poitiers, France. Corrections and new entries: see **Contribute**.")
st.subheader("Licenses")
# TODO(authors): confirm the data license.
st.markdown("Code: MIT License. Data: license to be confirmed by the authors. Each listed dataset keeps its own "
            "license, shown on its page.")
st.caption(f"Data exported {meta['exported']}.")
