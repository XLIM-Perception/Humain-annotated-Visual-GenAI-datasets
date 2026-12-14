import streamlit as st

from lib import ACCESS_ICON, CODE_ICON, CODE_LABEL, bullet_list, fmt, load, table, table_config

st.set_page_config(page_title="Search datasets", page_icon="🔎", layout="wide")
meta, ds = load()

st.title("🔎 Search datasets")

# ------------------------------------------------------------------ filters
with st.sidebar:
    st.header("Filters")
    query = st.text_input("Search", placeholder="name, generator, keyword…")
    modality = st.multiselect("Modality", ["image", "video"], format_func=str.capitalize)
    tasks = st.multiselect("Task", sorted({d["task"] for d in ds if d["task"]}))
    years = sorted({int(d["release_date"][:4]) for d in ds if d["release_date"]})
    yr = st.slider("Released", years[0], years[-1], (years[0], years[-1]))
    methods = st.multiselect("Judgment method (any of)", sorted(meta["methods"].values()))
    settings = st.multiselect("Annotation setting", list(meta["settings"].values()))
    constructs = st.multiselect("Judges (all of)", meta["constructs"],
                                help="Constructs after merging the labels used by dataset authors")
    uses = st.multiselect("Suitable for (any of)", sorted({u for d in ds for u in d["best_for"]}))
    access = st.multiselect("Access", ["public", "partial", "on request", "not released"])
    raw_only = st.checkbox("Raw per-rater answers released")
    min_rep = st.slider("Minimum reporting completeness (%)", 0, 100, 0, step=5)
    show_retracted = st.checkbox("Show retracted entries", value=False)
    show_new = st.checkbox("Include datasets released after the survey", value=True,
                           help=meta.get("post_snapshot")) if meta.get("n_post") else False


def keep(d):
    if d["retracted"] and not show_retracted:
        return False
    if d.get("post_survey") and not show_new:
        return False
    if query:
        hay = " ".join([d["name"], d["task"] or "", d["venue"] or "", " ".join(d["generators"]),
                        " ".join(d["dimensions"]), " ".join(d["description"])]).lower()
        if not all(w in hay for w in query.lower().split()):
            return False
    if modality and d["modality"] not in modality:
        return False
    if tasks and d["task"] not in tasks:
        return False
    if d["release_date"] and not (yr[0] <= int(d["release_date"][:4]) <= yr[1]):
        return False
    if methods and not set(methods) & set(d["method_components"]):
        return False
    if settings and d["setting"] not in settings:
        return False
    if constructs and not set(constructs) <= set(d["constructs"]):
        return False
    if uses and not set(uses) & set(d["best_for"]):
        return False
    if access and d["access"] not in access:
        return False
    if raw_only and d["checklist"].get("raw_answers_released") != "Y":
        return False
    if min_rep and (d["completeness"] or 0) < min_rep:
        return False
    return True


hits = [d for d in ds if keep(d)]
total = (meta["n_listed"] if show_retracted else meta["n_datasets"]) + (meta.get("n_post", 0) if show_new else 0)
st.caption(f"{len(hits)} of {total} datasets. Click a row to open it; click a column header to sort.")
event = st.dataframe(table(hits), column_config=table_config(), hide_index=True, use_container_width=True,
                     on_select="rerun", selection_mode="single-row", key="results")

# ------------------------------------------------------------------ selection (row click or ?dataset=Name)
selected = None
rows = event.selection.rows if event and event.selection else []
if rows:
    selected = hits[rows[0]]
    st.query_params["dataset"] = selected["name"]
elif "dataset" in st.query_params:
    selected = next((d for d in ds if d["name"] == st.query_params["dataset"]), None)
    if selected is None:
        st.warning(f"No dataset named “{st.query_params['dataset']}”.")

if selected is None:
    st.info("Select a dataset in the table to see its details.")
    st.stop()

# ------------------------------------------------------------------ detail view
d = selected
st.divider()
st.header(d["name"] + ("  ·  retracted" if d["retracted"] else ""))
st.caption(f"{d['modality'].capitalize()} · {d['task']} · released {fmt(d['release_date'], 'unknown')} · {d['venue']}")
if d.get("post_survey"):
    st.info("Released after the survey's search period and added to this catalog later; not part of the "
            "survey's statistics. Fields not yet coded are shown as not disclosed.")
if d["retracted"]:
    st.error("This publication was retracted. It is listed for completeness and excluded from the survey's statistics.")

m = st.columns(5)
ND = "Not disclosed by the publication"
m[0].metric("Judged items", fmt(d["n_items"], "–"), help=ND if fmt(d["n_items"], "") == "" else None)
m[1].metric("Generative models", fmt(d["n_models"], "–"), help=ND if fmt(d["n_models"], "") == "" else None)
m[2].metric("Raters", fmt(d["n_subjects"], "–"), help=ND if fmt(d["n_subjects"], "") == "" else None)
m[3].metric("Access", ACCESS_ICON.get(d["access"], fmt(d["access"], "unknown")))
m[4].metric("Reporting completeness", "–" if d["completeness"] is None else f"{d['completeness']}%")

overview, content, study, reporting, lineage = st.tabs(
    ["Overview", "Generated content", "Human study", "Reporting checklist", "Reuse and lineage"])

with overview:
    if d["distinctive"]:
        st.success(f"**Why it matters.** {d['distinctive']}")
    if d["caveat"]:
        st.warning(f"**Before reusing.** {d['caveat']}")
    st.markdown("**Profile**")
    for p in d["description"]:
        st.markdown(p.replace("$", r"\$"))
    st.markdown("**Links**")
    st.markdown(bullet_list([f"[{u}]({u})" for u in d["links"]], "no link recorded"))
    st.markdown(f"**License:** {fmt(d['license'], 'not stated')}")
    if d["best_for"]:
        st.markdown("**Suitable for:** " + ", ".join(d["best_for"]))

with content:
    c1, c2 = st.columns(2)
    c1.markdown(f"**Task:** {d['task']}  \n**Prompts:** {fmt(d['n_prompts'])}  \n**Judged items:** {fmt(d['n_items'])}  \n"
                f"**Generative models:** {fmt(d['n_models'])}")
    if d["latest_generator_year"]:
        c1.markdown(f"**Most recent generator:** {d['latest_generator_year']}")
    c2.markdown("**Generators**")
    c2.markdown(bullet_list(d["generators"]))

with study:
    c1, c2 = st.columns(2)
    c1.markdown(f"**Method:** {', '.join(d['method_components']) or fmt(d['method'])}  \n"
                f"**Granularity:** {fmt(d['granularity'])}  \n**Setting:** {fmt(d['setting'])}  \n"
                f"**Raters:** {fmt(d['n_subjects'])}")
    c1.markdown("**Constructs judged:** " + (", ".join(d["constructs"]) or "_none recorded_"))
    c2.markdown("**Dimensions as named by the authors**")
    c2.markdown(bullet_list(d["dimensions"]))

with reporting:
    if d.get("post_survey"):
        st.info("Not yet coded: this dataset was added after the survey and has not been coded against the reporting checklist.")
    else:
        st.markdown("Which items of the survey's reporting checklist the publication reports "
                    "(🟢 reported, 🟡 partially, ⚪ not reported, – not applicable).")
        groups = {}
        for k, label in meta["items"].items():
            groups.setdefault(meta["item_groups"][k], []).append((k, label))
        cols = st.columns(len(groups))
        for col, (g, items) in zip(cols, groups.items()):
            col.markdown(f"**{g}**")
            col.markdown("  \n".join(f"{CODE_ICON[d['checklist'].get(k)]} {label}" for k, label in items),
                         help="Definitions are in the Glossary.")
        st.caption("Coded from the publication, its appendix and supplementary material, and the official repository.")

with lineage:
    c1, c2 = st.columns(2)
    c1.markdown("**Reuses (prompts, images, videos or labels from)**")
    c1.markdown(bullet_list(d["reuses"]))
    c2.markdown("**Evaluators trained on its labels by the authors**")
    c2.markdown(bullet_list(d["trained_models"]))
    if d["downstream_models"]:
        c2.markdown("**Used downstream by**")
        c2.markdown(bullet_list(d["downstream_models"]))

st.caption(f"Link to this dataset: add `?dataset={d['name']}` to this page's address.")
