import os

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import streamlit as st

import eda_charts as C
from eda_data import (INDICATORS, best_year, coverage_by_year, describe_by_year, describe_table, load_master, quality_summary,
                      series, validate_master)

DATA_DIR = os.environ.get("EDA_DATA_DIR") or None
st.set_page_config(page_title="Bridging the Gap: Youth, Education & Employment", layout="wide")


@st.cache_data(show_spinner=False)
def get_master(folder):
    return load_master(folder)


m, aggregates = get_master(DATA_DIR)
PAGES = ["1. Overview", "2. Education & Training", "3. NEET & Gender", "4. Relationship Analysis", "5. Geographical Analysis", "6. Temporal Analysis"]
LABELS = {k: v["label"] for k, v in INDICATORS.items()}

st.title("Bridging the Gap: Youth, Education & Employment")
st.caption("SDG 4 and SDG 8. Exploratory analysis of the NEET rate, formal education participation and non-formal education and training participation. "
           "Education indicators refer to participation during the previous 12 months. Associations only, no causal claims.")

page = st.sidebar.radio("Page", PAGES)
st.sidebar.markdown("### Filters")
ind = st.sidebar.selectbox("Indicator", list(INDICATORS), format_func=lambda k: LABELS[k])
sexes = INDICATORS[ind]["sexes"]
if len(sexes) > 1:
    sex = st.sidebar.selectbox("Gender", sexes)
else:
    sex = sexes[0]
    st.sidebar.caption("Formal education is available for Total only. There are no Male/Female values.")
include_derived = st.sidebar.checkbox("Include derived non-formal Total values (sensitivity check)", value=False)
direct_only = not include_derived
cov = coverage_by_year(m, ind, sex, direct_only)
years = sorted(cov.index.astype(int).tolist(), reverse=True)
if years:
    default_year = best_year(m, [(ind, sex)], direct_only)
    year = st.sidebar.selectbox("Year", years, index=years.index(default_year) if default_year in years else 0, format_func=lambda y: f"{y} ({int(cov[y])} countries)")
else:
    year = None
    st.sidebar.warning("No data for this selection.")
pool = sorted(series(m, ind, sex, direct_only)["country"].unique().tolist())
default_countries = C.top_countries(m, ind, sex, 5, direct_only)
chosen = st.sidebar.multiselect("Countries (trends and profiles)", pool, default=default_countries)
top_n = st.sidebar.slider("Top / Bottom N", 5, 20, 10)
st.sidebar.caption("Aggregates (regions, income groups, World) are excluded from every chart on this page.")

if year is not None:
    st.info(f"Selection: {INDICATORS[ind]['short']} | gender: {sex} | year: {year} | {int(cov[year])} reporting countries | unit: %"
            + ("" if ind != "nonformal" or sex != "Total" else (" | Total = directly reported values only" if direct_only else " | Total includes derived values")))


def csv_bytes(df):
    return df.to_csv(index=False).encode("utf-8")


def show(ch, name):
    if ch.fig is None:
        st.warning(ch.caption)
        return
    if ch.data is None or ch.data.empty:
        st.warning(ch.caption)
        plt.close(ch.fig)
        return
    st.pyplot(ch.fig)
    plt.close(ch.fig)
    st.caption(ch.caption)
    cols = ch.data.columns
    n_c = ch.data["country"].nunique() if "country" in cols else None
    st.caption(f"Coverage: {len(ch.data):,} rows" + (f" from {n_c} countries" if n_c else "") + " in the chart data.")
    st.download_button("Download chart data (CSV)", csv_bytes(ch.data), file_name=f"{name}.csv", mime="text/csv", key=f"dl_{name}_{page}")


def show_map(indicator, gender, yr, name):
    ch = C.fig_choropleth(m, indicator, gender, yr, direct_only)
    if ch.fig is None:
        st.info(ch.caption)
        return
    st.plotly_chart(ch.fig, use_container_width=True)
    st.caption(ch.caption)
    st.download_button("Download map data (CSV)", csv_bytes(ch.data), file_name=f"{name}.csv", mime="text/csv", key=f"dl_{name}_{page}")


def interactive_scatter(ch, xl, yl):
    try:
        import plotly.express as px
        import plotly.graph_objects as go
    except ImportError:
        return False
    d = ch.data
    try:
        fig = px.scatter(d, x="x", y="y", hover_name="country", hover_data={"year": True, "x": ":.1f", "y": ":.1f"}, labels={"x": xl, "y": yl}, opacity=.65)
        stt = ch.stats
        xs = np.linspace(d["x"].min(), d["x"].max(), 50)
        fig.add_trace(go.Scatter(x=xs, y=stt["intercept"] + stt["slope"] * xs, mode="lines", name="linear fit", line=dict(color="black")))
        fig.update_layout(margin=dict(l=0, r=0, t=30, b=0), title=f"{yl} vs {xl} (hover for country and year)")
        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.caption(f"Interactive version unavailable: {e}")
        return False
    return True


def spec_picker(label, key, default_ind=0):
    keys = list(INDICATORS)
    i = st.selectbox(f"{label}: indicator", keys, index=default_ind, format_func=lambda k: LABELS[k], key=f"{key}_i")
    opts = INDICATORS[i]["sexes"]
    s = st.selectbox(f"{label}: gender", opts, key=f"{key}_s") if len(opts) > 1 else opts[0]
    return i, s


SCATTERS = {
    "Formal participation vs NEET (Total)": (("formal", "Total"), ("neet", "Total"), 0),
    "Non-formal training vs NEET: Male": (("nonformal", "Male"), ("neet", "Male"), 0),
    "Non-formal training vs NEET: Female": (("nonformal", "Female"), ("neet", "Female"), 0),
    "Non-formal training vs NEET: Total (directly reported)": (("nonformal", "Total"), ("neet", "Total"), 0),
    "Formal vs non-formal participation (Total)": (("formal", "Total"), ("nonformal", "Total"), 0),
    "Gender training gap vs gender NEET gap": None,
    "Lag: formal in year t vs NEET in year t+1": (("formal", "Total"), ("neet", "Total"), 1),
    "Lag: non-formal Total in year t vs NEET in year t+1": (("nonformal", "Total"), ("neet", "Total"), 1),
}

if page == PAGES[0]:
    st.header("Overview")
    cols = st.columns(3)
    for col, (i, s) in zip(cols, [("neet", "Total"), ("formal", "Total"), ("nonformal", sex if sex != "Total" else "Male")]):
        d = series(m, i, s, direct_only)
        yr = year if year in d["year"].values else (int(d["year"].max()) if len(d) else None)
        sub = d[d["year"] == yr] if yr is not None else d
        with col:
            st.metric(f"{INDICATORS[i]['short']} ({s}), median {yr}", f"{sub['value'].median():.1f}%" if len(sub) else "n/a", help=f"{sub['country'].nunique()} reporting countries")
            st.caption(f"{sub['country'].nunique()} countries, year {yr}")
    st.caption("The three indicators are shown separately. They are not combined into one score because the education percentages overlap and are not shares of a 100% total.")
    st.subheader("NEET map")
    if year is not None:
        show_map("neet", sex if ind == "neet" else "Total", year if ind == "neet" else best_year(m, [("neet", "Total")], direct_only), "overview_map_neet")
    st.subheader("Coverage and trends")
    show(C.fig_coverage_trend(m, sex if sex != "Total" else "Total", direct_only), "overview_coverage_trend")
    st.subheader("Data-quality note")
    st.dataframe(quality_summary(m))
    st.caption("Derived Total non-formal values are averages of Male and Female values; use directly reported Totals for the primary analysis. "
               "Coverage is uneven across years and countries, especially for non-formal training. Missing values are never treated as zero.")
    st.dataframe(describe_table(m, direct_only))

elif page == PAGES[1]:
    st.header("Education & Training")
    tabs = st.tabs(["Distributions", "Formal vs non-formal", "Non-formal by gender", "Rankings", "Trends"])
    with tabs[0]:
        show(C.fig_histograms(m, sex, None, direct_only), "edu_histograms")
        st.dataframe(describe_by_year(m, ind, sex, direct_only))
    with tabs[1]:
        show(C.fig_boxplots(m, None, direct_only), "edu_boxplots")
        show(C.fig_scatter(m, ("formal", "Total"), ("nonformal", "Total"), 0, True, 500, "Non-formal vs formal participation (Total)"), "edu_formal_vs_nonformal")
    with tabs[2]:
        show(C.fig_dumbbell(m, "nonformal", year if ind == "nonformal" else None, 30, direct_only), "edu_dumbbell")
        show(C.fig_gender_gap(m, "nonformal", year if ind == "nonformal" else None, 40, direct_only), "edu_gender_gap")
    with tabs[3]:
        r_ind = ind if ind != "neet" else "formal"
        r_sex = sex if ind != "neet" else "Total"
        show(C.fig_rank(m, r_ind, r_sex, year if ind != "neet" else None, top_n, direct_only), "edu_rank")
    with tabs[4]:
        show(C.fig_trends(m, chosen if chosen else None, "Total" if sex == "Total" else sex, direct_only), "edu_trends")

elif page == PAGES[2]:
    st.header("NEET & Gender")
    neet_sex = sex if ind == "neet" else "Total"
    neet_year = year if ind == "neet" else None
    show(C.fig_histograms(m, neet_sex, None, direct_only), "neet_histograms")
    show(C.fig_boxplots(m, None, direct_only), "neet_boxplots")
    show(C.fig_gender_gap(m, "neet", neet_year, 40, direct_only), "neet_gender_gap")
    show(C.fig_dumbbell(m, "neet", neet_year, 30, direct_only), "neet_dumbbell")
    show(C.fig_rank(m, "neet", neet_sex, neet_year, top_n, direct_only), "neet_rank")
    show_map("neet", neet_sex, neet_year if neet_year else best_year(m, [("neet", neet_sex)], direct_only), "neet_map")

elif page == PAGES[3]:
    st.header("Relationship Analysis")
    st.warning("NEET excludes people in education or training, so part of a negative relationship is built into the definitions. Read these charts as descriptive associations.")
    pick = st.selectbox("Relationship", list(SCATTERS))
    nb = st.slider("Bootstrap resamples (country-level)", 200, 2000, 500, step=100)
    if SCATTERS[pick] is None:
        ch = C.fig_gap_relation(m, direct_only, nb)
    else:
        xs, ys, lag = SCATTERS[pick]
        ch = C.fig_scatter(m, xs, ys, lag, direct_only, nb, pick)
    show(ch, "relationship")
    if ch.stats and ch.stats.get("ok") and SCATTERS[pick] is not None:
        xs, ys, lag = SCATTERS[pick]
        interactive_scatter(ch, f"{INDICATORS[xs[0]]['short']} ({xs[1]}) %", f"{INDICATORS[ys[0]]['short']} ({ys[1]}) %")
    if ch.stats and ch.stats.get("ok"):
        s = ch.stats
        st.dataframe(pd.DataFrame([{"n": s["n"], "countries": s["countries"], "Pearson r": round(s["pearson"], 3), "Spearman rho": round(s["spearman"], 3),
                                    "Spearman 95% CI": f"{s['spearman_ci'][0]:.2f} to {s['spearman_ci'][1]:.2f}", "slope": round(s["slope"], 3),
                                    "R2": round(s["r2"], 3), "one obs. per country rho": round(s["latest_spearman"], 3) if s["latest_n"] >= 8 else None}]))
    if st.checkbox("Show custom comparison", value=False):
        xs = spec_picker("X axis", "cx", 1)
        ys = spec_picker("Y axis", "cy", 0)
        show(C.fig_scatter(m, xs, ys, 0, direct_only, nb), "custom_relationship")

elif page == PAGES[4]:
    st.header("Geographical Analysis")
    tabs = st.tabs(["Maps", "Country ranking", "Quadrant analysis", "Country profile"])
    with tabs[0]:
        for i, s in [("neet", "Total"), ("neet", "Male"), ("neet", "Female"), ("formal", "Total"), ("nonformal", "Male"), ("nonformal", "Female")]:
            if st.checkbox(f"Show map: {INDICATORS[i]['short']} ({s})", value=(i, s) in [("neet", "Total"), ("formal", "Total")], key=f"map_{i}_{s}"):
                yrs = sorted(coverage_by_year(m, i, s, direct_only).index.astype(int).tolist(), reverse=True)
                if yrs:
                    my = st.selectbox("Year", yrs, index=yrs.index(best_year(m, [(i, s)], direct_only)) if best_year(m, [(i, s)], direct_only) in yrs else 0, key=f"mapyear_{i}_{s}")
                    show_map(i, s, my, f"map_{i}_{s}")
    with tabs[1]:
        show(C.fig_rank(m, ind, sex, year, top_n, direct_only), "geo_rank")
    with tabs[2]:
        xs = spec_picker("X axis", "qx", 1)
        ys = spec_picker("Y axis", "qy", 0)
        qy = best_year(m, [xs, ys], direct_only)
        cand = sorted(set(series(m, xs[0], xs[1], direct_only)["year"]) & set(series(m, ys[0], ys[1], direct_only)["year"]), reverse=True)
        if cand:
            qyear = st.selectbox("Year for quadrant analysis", cand, index=cand.index(qy) if qy in cand else 0)
            show(C.fig_quadrant(m, xs, ys, qyear, direct_only), "quadrant")
        else:
            st.warning("No year has both selected indicators.")
    with tabs[3]:
        who = st.selectbox("Country", pool if pool else ["(none)"])
        if pool:
            show(C.fig_trends(m, [who], sex, direct_only), "country_profile_trends")
            show(C.fig_gender_trends(m, [who], direct_only), "country_profile_gender")

else:
    st.header("Temporal Analysis")
    tabs = st.tabs(["Trends", "Coverage", "Gender trends", "Slope chart", "Heatmap", "Bump chart", "Small multiples", "Data availability", "Year-over-year change"])
    with tabs[0]:
        show(C.fig_trends(m, chosen if chosen else None, sex, direct_only), "trends")
    with tabs[1]:
        show(C.fig_coverage_trend(m, sex, direct_only), "coverage_trend")
    with tabs[2]:
        show(C.fig_gender_trends(m, chosen[:4] if chosen else None, direct_only), "gender_trends")
    with tabs[3]:
        yrs = sorted(cov.index.astype(int).tolist())
        if len(yrs) >= 2:
            pair = C.best_year_pair(m, ind, sex, direct_only) or (yrs[0], yrs[-1])
            a = st.selectbox("From year", yrs, index=yrs.index(pair[0]) if pair[0] in yrs else 0)
            b = st.selectbox("To year", yrs, index=yrs.index(pair[1]) if pair[1] in yrs else len(yrs) - 1)
            show(C.fig_slope(m, ind, sex, a, b, 20, direct_only), "slope")
        else:
            st.warning("Not enough years for a slope chart.")
    with tabs[4]:
        show(C.fig_heatmap(m, ind, sex, 40, direct_only), "heatmap")
    with tabs[5]:
        show(C.fig_bump(m, ind, sex, None, 12, direct_only), "bump")
    with tabs[6]:
        show(C.fig_small_multiples(m, ind, sex, chosen if chosen else None, 4, 12, direct_only), "small_multiples")
    with tabs[7]:
        show(C.fig_availability(m, ind, sex, 60), "availability")
    with tabs[8]:
        who = st.selectbox("Country", ["(best covered)"] + pool, key="yoy_country")
        show(C.fig_yoy(m, ind, sex, None if who == "(best covered)" else who, direct_only), "yoy")

with st.expander("Validation checks run on the data"):
    for line in validate_master(m, aggregates):
        st.write("✔ " + line)
