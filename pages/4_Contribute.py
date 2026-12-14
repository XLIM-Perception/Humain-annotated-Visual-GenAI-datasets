import json

import streamlit as st

from lib import load

st.set_page_config(page_title="Contribute", page_icon="🤝", layout="centered")
meta, ds = load()
st.title("🤝 Contribute")

# TODO(authors): set the real contact address and issue tracker before deployment.
CONTACT = "TODO@xlim.fr"
ISSUES = "https://github.com/TODO/issues"

st.markdown(
    "Dataset authors and users are invited to send corrections and new entries, so that the catalog and the "
    "survey's audit can be repeated as the field evolves."
)
st.markdown(
    f"- **Report an error** or **propose a dataset**: open an issue at [{ISSUES}]({ISSUES}) or write to "
    f"[{CONTACT}](mailto:{CONTACT}).\n"
    "- Please include the dataset name, the link to its paper and repository, and, for corrections, where in the "
    "paper the information is given (section or page)."
)

st.subheader("Template for a new dataset")
st.markdown("Fill in what the publication reports; leave a field empty when it is not disclosed.")
template = {k: "" for k in ["name", "modality (image/video)", "task", "paper_url", "repo_url", "release_date",
                            "n_prompts", "n_items (judged)", "n_models", "generators", "method", "setting",
                            "n_subjects", "dimensions", "access", "license"]}
template["checklist (Y/P/N)"] = {v: "" for v in meta["items"].values()}
st.download_button("Download the template (JSON)", json.dumps(template, indent=2), file_name="new_dataset.json",
                   mime="application/json")
st.caption("No personal data is collected by this site.")
