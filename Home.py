import streamlit as st

from lib import load

st.set_page_config(page_title="AIGC Human-Judgment Datasets", page_icon="🔬", layout="wide")
meta, ds = load()
analysed = [d for d in ds if not d["retracted"] and not d.get("post_survey")]

st.title("🔬 AIGC Human-Judgment Dataset Explorer")
st.markdown(
    "Find, filter and compare datasets that pair **AI-generated images and videos** with **human judgments** "
    "(ratings, preferences, annotations). Every entry was read and coded for the survey *Subjective Assessment of "
    "AI-Generated Visual Content: A Systematic Survey* (Ibrahim, Sendjasni and Larabi), including what its "
    "publication reports about the human study."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Datasets", len(analysed))
c2.metric("Image datasets", sum(d["modality"] == "image" for d in analysed))
c3.metric("Video datasets", sum(d["modality"] == "video" for d in analysed))
c4.metric("Publicly released", sum(d["access"] == "public" for d in analysed))

if meta.get("n_post"):
    st.info(f"**{meta['n_post']} newer dataset{'s' if meta['n_post'] > 1 else ''}** released after the survey's search "
            f"period {'are' if meta['n_post'] > 1 else 'is'} also listed in Search (marked *new*). The figures on this page "
            "cover the surveyed datasets only.")
if st.button("Search the datasets →", type="primary"):
    st.switch_page("pages/1_Search.py")

# ------------------------------------------------------------------ evolution of the field
import altair as alt  # noqa: E402
import pandas as pd  # noqa: E402

BLUE, ORANGE, INK, MUTED, GRID = "#2A78D6", "#EB6834", "#0B0B0B", "#52514E", "#E4E3DF"
COLORS = alt.Scale(domain=["Image", "Video"], range=[BLUE, ORANGE])
ev = pd.DataFrame([{"name": d["name"], "Modality": d["modality"].capitalize(),
                    "date": pd.Timestamp(d["release_date"]), "items": d["n_items_num"],
                    "completeness": d["completeness"]} for d in analysed if d["release_date"]])
ev["half"] = ev["date"].dt.year.astype(str) + " H" + ((ev["date"].dt.month > 6) + 1).astype(str)
halves = sorted(ev["half"].unique())


def style(chart):
    return (chart.configure_view(stroke=None)
            .configure_axis(labelColor=MUTED, titleColor=MUTED, gridColor=GRID, domain=False, tickColor=GRID,
                            labelFontSize=11, titleFontSize=11, titleFontWeight="normal")
            .configure_legend(labelColor=INK, titleColor=MUTED, orient="top", title=None, labelFontSize=11)
            .properties(height=260))


st.divider()
st.subheader("How the field evolved")
g1, g2 = st.columns(2)

with g1:
    counts = ev.groupby(["half", "Modality"]).size().reset_index(name="datasets")
    first, last = ev[ev["half"] == halves[0]].shape[0], ev[ev["half"] == halves[-2]].shape[0]
    st.markdown("**New datasets per half-year**")
    st.caption(f"From {first} in {halves[0]} to {last} in {halves[-2]}. {halves[-1]} covers the search period only "
               "(to 21 October 2026).")
    bars = alt.Chart(counts).mark_bar(stroke="white", strokeWidth=2).encode(
        x=alt.X("half:O", title=None, sort=halves, axis=alt.Axis(labelAngle=0)),
        y=alt.Y("datasets:Q", title="Datasets", axis=alt.Axis(tickMinStep=1)),
        color=alt.Color("Modality:N", scale=COLORS),
        order=alt.Order("Modality:N"),
        tooltip=[alt.Tooltip("half:O", title="Period"), "Modality:N", alt.Tooltip("datasets:Q", title="Datasets")])
    st.altair_chart(style(bars), use_container_width=True)

with g2:
    sc = ev.dropna(subset=["items"])
    early = sc[sc["date"].dt.year == 2023]["items"].median()
    late = sc[sc["date"].dt.year >= 2025]["items"].median()
    st.markdown("**Judged items per dataset**")
    st.caption(f"A typical dataset still has a few thousand judged items (median {early:,.0f} in 2023, "
               f"{late:,.0f} in 2025–2026), while the largest reached {sc['items'].max():,.0f}. Logarithmic scale.")
    dots = alt.Chart(sc).mark_circle(size=70, opacity=0.85, stroke="white", strokeWidth=1).encode(
        x=alt.X("date:T", title=None,
                scale=alt.Scale(domain=[alt.DateTime(year=2023, month=1, date=1),
                                        alt.DateTime(year=2026, month=12, date=31)]),
                axis=alt.Axis(format="%Y", values=[alt.DateTime(year=y, month=1, date=1) for y in range(2023, 2027)])),
        y=alt.Y("items:Q", title="Judged items (log scale)", scale=alt.Scale(type="log", domain=[50, 2e6]),
                axis=alt.Axis(format="~s", values=[100, 1000, 10000, 100000, 1000000])),
        color=alt.Color("Modality:N", scale=COLORS),
        tooltip=[alt.Tooltip("name:N", title="Dataset"), "Modality:N",
                 alt.Tooltip("date:T", title="Released", format="%b %Y"),
                 alt.Tooltip("items:Q", title="Judged items", format=",.0f")])
    st.altair_chart(style(dots), use_container_width=True)

rep = ev.dropna(subset=["completeness"]).groupby("half")["completeness"].agg(
    median="median", q1=lambda x: x.quantile(0.25), q3=lambda x: x.quantile(0.75), n="size").reset_index()
st.markdown("**Reporting completeness of new datasets**")
st.caption("Median share of the survey's reporting checklist covered by datasets released in each half-year "
           f"(band: middle half of the datasets). The median stays between {rep['median'].min():.0f}% and "
           f"{rep['median'].max():.0f}% in every period: reporting did not improve as the field grew.")
band = alt.Chart(rep).mark_area(color=BLUE, opacity=0.15).encode(
    x=alt.X("half:O", sort=halves, title=None, axis=alt.Axis(labelAngle=0)),
    y=alt.Y("q1:Q", title="Reporting completeness (%)", scale=alt.Scale(domain=[0, 100])), y2="q3:Q")
line = alt.Chart(rep).mark_line(color=BLUE, strokeWidth=2, point=alt.OverlayMarkDef(size=70, filled=True,
                                                                                      color=BLUE)).encode(
    x=alt.X("half:O", sort=halves), y="median:Q",
    tooltip=[alt.Tooltip("half:O", title="Period"), alt.Tooltip("median:Q", title="Median (%)", format=".0f"),
             alt.Tooltip("q1:Q", title="25th percentile", format=".0f"),
             alt.Tooltip("q3:Q", title="75th percentile", format=".0f"), alt.Tooltip("n:Q", title="Datasets")])
st.altair_chart(style(band + line).properties(height=220), use_container_width=True)

st.divider()
left, right = st.columns([3, 2])
with left:
    st.subheader("What you can do")
    st.markdown(
        "- **Search** by name, generator, task, judgment method, judged dimension, access, or reporting quality.\n"
        "- **Open a dataset** to see its content, human study, release, and a short note on what to check before "
        "reusing it.\n"
        "- **Compare** up to four datasets side by side.\n"
        "- **Check the reporting**: for each dataset, which of the survey's checklist items its publication reports."
    )
with right:
    st.subheader("About the data")
    st.markdown(
        f"- {meta['snapshot']}.\n"
        "- *Judged items* counts generated images or videos that received human judgments.\n"
        "- *Released* is the date of the first public version (usually arXiv v1).\n"
        "- Values come from each dataset's publication and official repository; *not disclosed* means the "
        "publication does not say.\n"
        "- Spotted an error or a missing dataset? See **Contribute**."
    )
st.caption(f"Data exported {meta['exported']}. {meta['n_listed'] - meta['n_datasets']} retracted entry listed for completeness.")
