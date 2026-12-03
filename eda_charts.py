from collections import namedtuple
from itertools import combinations

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import ListedColormap

from eda_data import INDICATORS, best_year, corr_stats, gap_vs_gap, gender_pairs, matched, series

plt.rcParams.update({
    "font.family": "serif", "font.serif": ["Times New Roman", "Liberation Serif", "DejaVu Serif"],
    "font.size": 10.5, "axes.titlesize": 11.5, "axes.spines.top": False, "axes.spines.right": False,
    "axes.grid": True, "grid.alpha": .25, "axes.axisbelow": True, "figure.dpi": 110,
})

Chart = namedtuple("Chart", ["fig", "caption", "data", "stats"], defaults=[None])
COLORS = {"neet": "#c0392b", "formal": "#1f77b4", "nonformal": "#2a9d8f", "Male": "#1f77b4", "Female": "#d97b29", "Total": "#6b7280"}
UNIT = "%"
SOURCES = "Sources: ILOSTAT (NEET), UNESCO UIS (education participation)"
GAP_RULE = 3


def short(ind, sex=None):
    s = INDICATORS[ind]["short"]
    return f"{s} ({sex})" if sex else s


def note(year=None, sex=None, n=None, countries=None, unit=UNIT, extra=None):
    parts = []
    if year is not None:
        parts.append(f"Year: {year}")
    if sex is not None:
        parts.append(f"Gender: {sex}")
    parts.append(f"Unit: {unit}")
    if n is not None:
        parts.append(f"n = {n:,} observations" + (f", {countries} {'country' if countries == 1 else 'countries'}" if countries is not None else ""))
    if extra:
        parts.append(extra)
    return " | ".join(parts)


def finish(fig, text, title=None):
    if title:
        fig.suptitle(title, fontsize=13, fontweight="bold")
    fig.tight_layout(rect=(0, 0.06, 1, 0.95 if title else 1))
    fig.text(0.012, 0.012, text, fontsize=8, color="#555555", ha="left", va="bottom", wrap=True)
    return fig


def empty(msg, title=""):
    fig, ax = plt.subplots(figsize=(6, 3))
    ax.axis("off")
    ax.text(.5, .5, msg, ha="center", va="center", wrap=True, fontsize=11)
    if title:
        ax.set_title(title)
    return Chart(fig, msg, pd.DataFrame())


def sign(x):
    return "higher" if x > 0 else "lower"


def top_countries(m, indicator, sex="Total", k=6, direct_only=True):
    s = series(m, indicator, sex, direct_only)
    return s.groupby("country")["year"].nunique().sort_values(ascending=False).head(k).index.tolist()


def break_gaps(years, values, max_gap=GAP_RULE):
    y, v = [], []
    for i, (a, b) in enumerate(zip(years, values)):
        if i and a - years[i - 1] > max_gap:
            y.append(np.nan)
            v.append(np.nan)
        y.append(a)
        v.append(b)
    return np.array(y, float), np.array(v, float)


def fig_histograms(m, sex="Total", year=None, direct_only=True, bins=25):
    specs = [("neet", sex), ("formal", "Total"), ("nonformal", sex)]
    fig, axs = plt.subplots(1, 3, figsize=(12, 3.8))
    parts, rows = [], []
    for ax, (ind, sx) in zip(axs, specs):
        s = series(m, ind, sx, direct_only)
        if year is not None:
            s = s[s["year"] == year]
        if s.empty:
            ax.text(.5, .5, "No data", ha="center", va="center", transform=ax.transAxes)
            ax.set_title(short(ind, sx))
            continue
        v = s["value"]
        ax.hist(v, bins=bins, color=COLORS[ind], edgecolor="white", alpha=.9)
        ax.axvline(v.median(), color="black", ls="--", lw=1.1, label=f"median {v.median():.1f}")
        ax.axvline(v.mean(), color="#444444", ls=":", lw=1.4, label=f"mean {v.mean():.1f}")
        ax.set_title(f"{short(ind, sx)}\nn = {len(v):,}, {s['country'].nunique()} countries", fontsize=10.5)
        ax.set_xlabel("Rate (%)")
        ax.set_ylabel("Observations")
        ax.legend(frameon=False, fontsize=8.5)
        rows.append(s.assign(indicator=ind, gender=sx))
        parts.append(f"{short(ind, sx)}: median {v.median():.1f}%, mean {v.mean():.1f}%, range {v.min():.1f}–{v.max():.1f}%, skewness {v.skew():.1f}")
    data = pd.concat(rows) if rows else pd.DataFrame()
    cap = "Distribution of country-level observations. " + "; ".join(parts) + ". Observations from the same country in different years are pooled, so they are not independent."
    return Chart(finish(fig, note(year if year else "all available", sex, extra="non-formal Total = directly reported values only" if direct_only else None), "Distributions of NEET, formal and non-formal participation"), cap, data)


def fig_boxplots(m, year=None, direct_only=True):
    fig, axs = plt.subplots(1, 3, figsize=(12, 4.2))
    rows, parts = [], []
    for ax, ind in zip(axs[:2], ["neet", "nonformal"]):
        g = gender_pairs(m, ind, direct_only)
        if year is not None:
            g = g[g["year"] == year]
        if g.empty:
            ax.text(.5, .5, "No matched Male/Female data", ha="center", va="center", transform=ax.transAxes)
            continue
        bp = ax.boxplot([g["male"], g["female"]], patch_artist=True, widths=.55, medianprops=dict(color="black", lw=1.6), flierprops=dict(markersize=3, alpha=.5))
        for p, c in zip(bp["boxes"], [COLORS["Male"], COLORS["Female"]]):
            p.set(facecolor=c, alpha=.65)
        ax.set_xticks([1, 2], [f"Male\nmedian {g['male'].median():.1f}", f"Female\nmedian {g['female'].median():.1f}"])
        ax.set_ylabel("Rate (%)")
        ax.set_title(f"{short(ind)}: Male vs Female\nn = {len(g)} matched country-years, {g['country'].nunique()} countries", fontsize=10.5)
        rows.append(g.assign(indicator=ind))
        parts.append(f"{short(ind)} median Male {g['male'].median():.1f}% vs Female {g['female'].median():.1f}%")
    d = matched(m, ("formal", "Total"), ("nonformal", "Total"))
    if year is not None:
        d = d[d["year"] == year]
    ax = axs[2]
    if len(d):
        bp = ax.boxplot([d["x"], d["y"]], patch_artist=True, widths=.55, medianprops=dict(color="black", lw=1.6), flierprops=dict(markersize=3, alpha=.5))
        for p, c in zip(bp["boxes"], [COLORS["formal"], COLORS["nonformal"]]):
            p.set(facecolor=c, alpha=.65)
        ax.set_xticks([1, 2], [f"Formal\nmedian {d['x'].median():.1f}", f"Non-formal (direct)\nmedian {d['y'].median():.1f}"])
        ax.set_ylabel("Rate (%)")
        ax.set_title(f"Total: formal vs non-formal\nn = {len(d)} matched country-years, {d['country'].nunique()} countries", fontsize=10.5)
        rows.append(d.rename(columns={"x": "formal", "y": "nonformal_direct"}).assign(indicator="formal_vs_nonformal"))
        parts.append(f"Total formal median {d['x'].median():.1f}% vs directly reported non-formal {d['y'].median():.1f}%")
    else:
        ax.text(.5, .5, "No matched Total data", ha="center", va="center", transform=ax.transAxes)
    cap = "Medians and spread by gender and by education type. " + "; ".join(parts) + ". The two education percentages overlap and are not shares of a 100% total."
    return Chart(finish(fig, note(year if year else "all available", "Male/Female and Total", extra="matched country-years only"), "Box plots: gender and education-type comparisons"), cap, pd.concat(rows) if rows else pd.DataFrame())


def fig_rank(m, indicator, sex="Total", year=None, n=10, direct_only=True):
    s = series(m, indicator, sex, direct_only)
    if year is None:
        year = best_year(m, [(indicator, sex)], direct_only)
    d = s[s["year"] == year].sort_values("value", ascending=False)
    if len(d) < 4:
        return empty(f"Fewer than 4 countries report {short(indicator, sex)} in {year}.", "Country ranking")
    n = min(n, len(d) // 2)
    top, bot = d.head(n), d.tail(n).sort_values("value")
    fig, axs = plt.subplots(1, 2, figsize=(11, 0.42 * n + 2.4))
    for ax, part, lab in [(axs[0], top.iloc[::-1], f"Highest {n}"), (axs[1], bot.iloc[::-1], f"Lowest {n}")]:
        names = [c + (" †" if indicator == "neet" and r.get("neet_break_flag", 0) == 1 else "") for c, r in zip(part["country"], part.to_dict("records"))]
        ax.barh(names, part["value"], color=COLORS[indicator], alpha=.85)
        for i, v in enumerate(part["value"]):
            ax.text(v, i, f" {v:.1f}", va="center", fontsize=9)
        ax.set_title(lab)
        ax.set_xlabel("Rate (%)")
        ax.set_xlim(0, d["value"].max() * 1.15)
    extra = "† = break in series flagged by source" if indicator == "neet" else None
    cap = (f"Of {len(d)} countries reporting {short(indicator, sex)} in {year}, {top.iloc[0]['country']} has the highest value ({top.iloc[0]['value']:.1f}%) and "
           f"{bot.iloc[0]['country']} the lowest ({bot.iloc[0]['value']:.1f}%). Rankings only include countries that report in this year.")
    return Chart(finish(fig, note(year, sex, len(d), len(d), extra=extra), f"{short(indicator, sex)}: highest and lowest countries, {year}"), cap, d)


def gender_year(m, indicator, year, direct_only=True):
    g = gender_pairs(m, indicator, direct_only)
    if year is None:
        year = best_year(m, [(indicator, "Male"), (indicator, "Female")], direct_only)
    return g[g["year"] == year].copy(), year


def fig_dumbbell(m, indicator, year=None, max_countries=30, direct_only=True):
    g, year = gender_year(m, indicator, year, direct_only)
    if g.empty:
        return empty(f"No country reports both Male and Female {short(indicator)} in {year}.", "Dumbbell chart")
    total = len(g)
    g = g.reindex(g["gap"].abs().sort_values(ascending=False).index).head(max_countries).sort_values("gap")
    fig, ax = plt.subplots(figsize=(8, 0.28 * len(g) + 2.2))
    ax.hlines(range(len(g)), g["male"], g["female"], color="#bbbbbb", lw=2)
    ax.scatter(g["male"], range(len(g)), color=COLORS["Male"], s=45, label="Male", zorder=3)
    ax.scatter(g["female"], range(len(g)), color=COLORS["Female"], s=45, label="Female", zorder=3)
    ax.set_yticks(range(len(g)), g["country"])
    ax.set_xlabel("Rate (%)")
    ax.legend(frameon=False, loc="lower right")
    shown = f"{len(g)} of {total} countries with the largest gaps shown" if total > len(g) else f"all {total} countries shown"
    hi = g.iloc[-1]
    cap = (f"Male and Female {short(indicator)} in {year} for countries reporting both. The largest Female-minus-Male difference is in {hi['country']} "
           f"({hi['gap']:+.1f} percentage points); {shown}.")
    return Chart(finish(fig, note(year, "Male and Female", total, total, extra=shown), f"{short(indicator)}: Male vs Female by country, {year}"), cap, g)


def fig_gender_gap(m, indicator, year=None, max_countries=40, direct_only=True):
    g, year = gender_year(m, indicator, year, direct_only)
    if g.empty:
        return empty(f"No country reports both Male and Female {short(indicator)} in {year}.", "Gender gap")
    total = len(g)
    g = g.reindex(g["gap"].abs().sort_values(ascending=False).index).head(max_countries).sort_values("gap")
    fig, ax = plt.subplots(figsize=(8, 0.26 * len(g) + 2.2))
    ax.barh(g["country"], g["gap"], color=[COLORS["Female"] if v > 0 else COLORS["Male"] for v in g["gap"]], alpha=.85)
    ax.axvline(0, color="black", lw=.9)
    for i, v in enumerate(g["gap"]):
        ax.text(v, i, f" {v:+.1f}" if v >= 0 else f"{v:+.1f} ", va="center", ha="left" if v >= 0 else "right", fontsize=8.5)
    ax.set_xlabel("Female minus Male (percentage points, pp)")
    higher = int((g["gap"] > 0).sum())
    cap = (f"Female minus Male {short(indicator)} in {year}. Female values are higher in {higher} of the {len(g)} countries shown "
           f"(median gap {g['gap'].median():+.1f} pp, all {total} reporting countries: {gender_pairs(m, indicator, direct_only).query('year == @year')['gap'].median():+.1f} pp).")
    return Chart(finish(fig, note(year, "Female − Male", total, total, unit="pp (gap)", extra=f"{len(g)} largest gaps shown" if total > len(g) else None), f"{short(indicator)}: gender gap by country, {year}"), cap, g)


def fig_scatter(m, x_spec, y_spec, lag=0, direct_only=True, n_boot=1000, title=None, color=None):
    d = matched(m, x_spec, y_spec, lag, direct_only)
    xl, yl = short(*x_spec), short(*y_spec) + (f" in year t+{lag}" if lag else "")
    if len(d) < 8:
        return empty(f"Too few matched country-years for {xl} and {yl}: n = {len(d)}.", title or f"{yl} vs {xl}")
    st = corr_stats(d, n_boot)
    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    ax.scatter(d["x"], d["y"], s=22, alpha=.55, color=color or COLORS[y_spec[0]])
    xs = np.linspace(d["x"].min(), d["x"].max(), 50)
    ax.plot(xs, st["intercept"] + st["slope"] * xs, color="black", lw=2)
    txt = (f"n = {st['n']} matched country-years, {st['countries']} countries\nPearson r = {st['pearson']:.2f} [{st['pearson_ci'][0]:.2f}, {st['pearson_ci'][1]:.2f}]\n"
           f"Spearman ρ = {st['spearman']:.2f} [{st['spearman_ci'][0]:.2f}, {st['spearman_ci'][1]:.2f}]\n"
           f"one obs. per country: ρ = {st['latest_spearman']:.2f} (n = {st['latest_n']})" if st["latest_n"] >= 8 else
           f"n = {st['n']} matched country-years, {st['countries']} countries\nPearson r = {st['pearson']:.2f}\nSpearman ρ = {st['spearman']:.2f}")
    ax.text(.97, .97, txt, transform=ax.transAxes, ha="right", va="top", fontsize=8.8, bbox=dict(boxstyle="round", fc="white", ec="#cccccc"))
    ax.set_xlabel(f"{xl} (%)")
    ax.set_ylabel(f"{yl} (%)")
    ttl = title or f"{yl} vs {xl}"
    ax.set_title(ttl)
    direction = "negatively" if st["spearman"] < 0 else "positively"
    cap = (f"Across {st['n']} matched country-years from {st['countries']} countries, {xl} is {direction} associated with {yl} "
           f"(Pearson r = {st['pearson']:.2f}, Spearman ρ = {st['spearman']:.2f}). Intervals in brackets are 95% bootstrap intervals that resample whole countries, "
           f"because repeated years from one country are not independent. This is an association, not a causal effect.")
    if y_spec[0] == "neet" or x_spec[0] == "neet":
        cap += " NEET excludes people in education or training, so part of a negative relationship is built into the definitions."
    if lag:
        cap += " The lagged comparison is exploratory only."
    extra = "matched on country and year" + (f", {lag}-year lag" if lag else "") + ("; non-formal Total = directly reported only" if direct_only and "nonformal" in (x_spec[0], y_spec[0]) and "Total" in (x_spec[1], y_spec[1]) else "")
    gender = x_spec[1] if x_spec[1] == y_spec[1] else f"{x_spec[1]} / {y_spec[1]}"
    return Chart(finish(fig, note(f"{d['year'].min()}–{d['year'].max()}", gender, st["n"], st["countries"], extra=extra)), cap, d, st)


def fig_gap_relation(m, direct_only=True, n_boot=1000):
    d = gap_vs_gap(m, direct_only)
    if len(d) < 8:
        return empty("Too few countries with both Male and Female values for both indicators.", "Gender gap relationship")
    st = corr_stats(d, n_boot)
    fig, ax = plt.subplots(figsize=(7.4, 4.9))
    ax.scatter(d["x"], d["y"], s=24, alpha=.6, color=COLORS["nonformal"])
    xs = np.linspace(d["x"].min(), d["x"].max(), 50)
    ax.plot(xs, st["intercept"] + st["slope"] * xs, color="black", lw=2)
    ax.axhline(0, color="#888888", lw=.8)
    ax.axvline(0, color="#888888", lw=.8)
    ax.text(.97, .97, f"n = {st['n']} matched country-years, {st['countries']} countries\nPearson r = {st['pearson']:.2f}\nSpearman ρ = {st['spearman']:.2f} [{st['spearman_ci'][0]:.2f}, {st['spearman_ci'][1]:.2f}]",
            transform=ax.transAxes, ha="right", va="top", fontsize=8.8, bbox=dict(boxstyle="round", fc="white", ec="#cccccc"))
    ax.set_xlabel("Non-formal training gap: Female minus Male (pp)")
    ax.set_ylabel("NEET gap: Female minus Male (pp)")
    ax.set_title("Gender gap in non-formal training vs gender gap in NEET")
    cap = (f"For {st['n']} country-years with both genders reported for both indicators ({st['countries']} countries), the gap in non-formal training participation "
           f"has a Spearman correlation of {st['spearman']:.2f} with the NEET gap. Points on the right of the vertical line are country-years where Female training is higher; "
           f"points above the horizontal line are where Female NEET is higher. This describes an association only.")
    return Chart(finish(fig, note(f"{d['year'].min()}–{d['year'].max()}", "Female − Male", st["n"], st["countries"], unit="pp (gaps)")), cap, d, st)


def fig_quadrant(m, x_spec, y_spec, year=None, direct_only=True, label_max=35):
    if year is None:
        year = best_year(m, [x_spec, y_spec], direct_only)
    d = matched(m, x_spec, y_spec, 0, direct_only)
    d = d[d["year"] == year] if year is not None else d.iloc[0:0]
    if len(d) < 6:
        return empty(f"Fewer than 6 countries have both indicators in {year}.", "Quadrant analysis")
    mx, my = d["x"].median(), d["y"].median()
    fig, ax = plt.subplots(figsize=(8.4, 6))
    ax.scatter(d["x"], d["y"], s=34, color=COLORS[y_spec[0]], alpha=.75)
    ax.axvline(mx, color="black", ls="--", lw=1)
    ax.axhline(my, color="black", ls="--", lw=1)
    dist = ((d["x"] - mx) / d["x"].std()) ** 2 + ((d["y"] - my) / d["y"].std()) ** 2
    lab = d if len(d) <= label_max else d.loc[dist.sort_values(ascending=False).head(label_max).index]
    for _, r in lab.iterrows():
        ax.annotate(r["country"], (r["x"], r["y"]), fontsize=7, xytext=(3, 3), textcoords="offset points")
    xn, yn = INDICATORS[x_spec[0]]["short"], INDICATORS[y_spec[0]]["short"]
    q = {"tr": ((d["x"] > mx) & (d["y"] > my)).sum(), "tl": ((d["x"] <= mx) & (d["y"] > my)).sum(),
         "br": ((d["x"] > mx) & (d["y"] <= my)).sum(), "bl": ((d["x"] <= mx) & (d["y"] <= my)).sum()}
    kw = dict(transform=ax.transAxes, fontsize=9, color="#444444", bbox=dict(fc="white", ec="none", alpha=.7))
    ax.text(.02, .98, f"Lower {xn} / Higher {yn}\n{q['tl']} countries", va="top", **kw)
    ax.text(.98, .98, f"Higher {xn} / Higher {yn}\n{q['tr']} countries", va="top", ha="right", **kw)
    ax.text(.02, .02, f"Lower {xn} / Lower {yn}\n{q['bl']} countries", va="bottom", **kw)
    ax.text(.98, .02, f"Higher {xn} / Lower {yn}\n{q['br']} countries", va="bottom", ha="right", **kw)
    ax.set_xlabel(f"{xn} (%)")
    ax.set_ylabel(f"{yn} (%)")
    cap = (f"In {year}, {len(d)} countries report both indicators. The dashed lines are the medians of these countries ({xn} {mx:.1f}%, {yn} {my:.1f}%), not policy targets. "
           f"{q['br']} countries fall in the higher {xn} / lower {yn} quadrant and {q['tl']} in the lower {xn} / higher {yn} quadrant.")
    gender = x_spec[1] if x_spec[1] == y_spec[1] else f"{x_spec[1]} / {y_spec[1]}"
    return Chart(finish(fig, note(year, gender, len(d), len(d), extra="split at median of the matched countries"), f"Quadrant analysis: {yn} vs {xn}, {year}"), cap, d.assign(median_x=mx, median_y=my))


def fig_trends(m, countries=None, sex="Total", direct_only=True, max_countries=6):
    if not countries:
        countries = top_countries(m, "formal", "Total", max_countries) if sex == "Total" else top_countries(m, "nonformal", sex, max_countries, direct_only)
    countries = list(countries)[:8]
    fig, axs = plt.subplots(1, 3, figsize=(13, 4.2), sharex=True)
    rows, empties = [], []
    for ax, (ind, sx) in zip(axs, [("neet", sex), ("formal", "Total"), ("nonformal", sex)]):
        s = series(m, ind, sx, direct_only)
        for c in countries:
            d = s[s["country"] == c].sort_values("year")
            if d.empty:
                empties.append(f"{c} ({short(ind)})")
                continue
            yy, vv = break_gaps(d["year"].tolist(), d["value"].tolist())
            ax.plot(yy, vv, marker="o", ms=4, lw=1.5, label=c)
            rows.append(d.assign(indicator=ind, gender=sx))
        ax.set_title(short(ind, sx))
        ax.set_xlabel("Year")
        ax.set_ylabel("Rate (%)")
        if not ax.lines:
            ax.text(.5, .5, "No observations for the\nselected countries", ha="center", va="center", transform=ax.transAxes, color="#777777")
    axs[0].legend(frameon=False, fontsize=8)
    data = pd.concat(rows) if rows else pd.DataFrame()
    n = len(data)
    cap = (f"Trends for {', '.join(countries)}. Each marker is an observed value; lines are not drawn across gaps longer than {GAP_RULE} years. "
           f"Countries without observations for an indicator are simply absent from that panel" + (f" ({'; '.join(empties[:6])})." if empties else "."))
    return Chart(finish(fig, note(f"{int(data['year'].min())}–{int(data['year'].max())}" if n else None, sex, n, len(countries), extra=f"formal is Total only; gaps > {GAP_RULE} years not connected"), "Time trends by country"), cap, data)


def fig_coverage_trend(m, sex="Total", direct_only=True):
    fig, axs = plt.subplots(2, 3, figsize=(13, 5.6), sharex="col", gridspec_kw={"height_ratios": [2, 1]})
    rows = []
    for j, (ind, sx) in enumerate([("neet", sex), ("formal", "Total"), ("nonformal", sex)]):
        s = series(m, ind, sx, direct_only)
        if s.empty:
            axs[0, j].text(.5, .5, "No data", ha="center", va="center", transform=axs[0, j].transAxes)
            continue
        g = s.groupby("year")["value"]
        q = pd.DataFrame({"median": g.median(), "q25": g.quantile(.25), "q75": g.quantile(.75), "n": g.size()})
        yy, med = break_gaps(q.index.tolist(), q["median"].tolist())
        lo = break_gaps(q.index.tolist(), q["q25"].tolist())[1]
        hi = break_gaps(q.index.tolist(), q["q75"].tolist())[1]
        axs[0, j].fill_between(yy, lo, hi, color=COLORS[ind], alpha=.2, label="middle 50% of countries")
        axs[0, j].plot(yy, med, color=COLORS[ind], marker="o", ms=3.5, lw=1.8, label="median")
        axs[0, j].set_title(short(ind, sx))
        axs[0, j].set_ylabel("Rate (%)")
        axs[0, j].legend(frameon=False, fontsize=8)
        axs[1, j].bar(q.index, q["n"], color="#9aa0a6")
        axs[1, j].set_ylabel("Reporting countries")
        axs[1, j].set_xlabel("Year")
        rows.append(q.reset_index().assign(indicator=ind, gender=sx))
    cap = ("Median and middle 50% of reporting countries by year, with the number of reporting countries below. Because the set of reporting countries changes from year to year, "
           "movements in the median can reflect which countries report as much as real change.")
    return Chart(finish(fig, note("all available", sex, extra="non-formal Total = directly reported only" if direct_only else None), "Coverage and central trend by year"), cap, pd.concat(rows) if rows else pd.DataFrame())


def fig_gender_trends(m, countries=None, direct_only=True, max_countries=4):
    g_nf = gender_pairs(m, "nonformal", direct_only)
    if countries is None:
        countries = g_nf.groupby("country")["year"].nunique().sort_values(ascending=False).head(max_countries).index.tolist()
    countries = list(countries)[:max_countries]
    if not countries:
        return empty("No country has both Male and Female non-formal values.", "Gender trends")
    fig, axs = plt.subplots(2, len(countries), figsize=(3.4 * len(countries) + 1, 6.2), squeeze=False, sharey="row")
    rows = []
    for j, c in enumerate(countries):
        for i, ind in enumerate(["neet", "nonformal"]):
            g = gender_pairs(m, ind, direct_only)
            d = g[g["country"] == c].sort_values("year")
            ax = axs[i, j]
            if d.empty:
                ax.text(.5, .5, "No years with both genders", ha="center", va="center", transform=ax.transAxes, fontsize=9)
            else:
                for col, name in [("male", "Male"), ("female", "Female")]:
                    yy, vv = break_gaps(d["year"].tolist(), d[col].tolist())
                    ax.plot(yy, vv, marker="o", ms=4, color=COLORS[name], label=name)
                rows.append(d.assign(indicator=ind))
            ax.set_title(f"{c}: {short(ind)}", fontsize=9.5)
            if j == 0:
                ax.set_ylabel("Rate (%)")
            if i == 1:
                ax.set_xlabel("Year")
    axs[0, 0].legend(frameon=False, fontsize=8)
    cap = ("Male and Female values for selected countries, using only years where both genders are available. Formal education is not available by gender and is therefore not shown. "
           "Some countries show near-zero non-formal values in some years and much higher values in others; this may reflect changes in survey coverage or definitions, so check the source before reading it as a real swing.")
    return Chart(finish(fig, note("available years", "Male and Female", extra="years with both genders only"), "Gender trends: NEET and non-formal training"), cap, pd.concat(rows) if rows else pd.DataFrame())


def best_year_pair(m, indicator, sex="Total", direct_only=True, min_gap=3, max_gap=10):
    s = series(m, indicator, sex, direct_only)
    sets = s.groupby("year")["country"].apply(set)
    best = None
    for a, b in combinations(sorted(sets.index), 2):
        if min_gap <= b - a <= max_gap:
            k = len(sets[a] & sets[b])
            if best is None or (k, b) > (best[0], best[2]):
                best = (k, a, b)
    return (best[1], best[2]) if best and best[0] >= 5 else None


def spread(values, gap):
    values = np.asarray(values, float)
    order = np.argsort(values)
    pos = values[order]
    adj = pos.copy()
    for i in range(1, len(adj)):
        if adj[i] - adj[i - 1] < gap:
            adj[i] = adj[i - 1] + gap
    adj += pos.mean() - adj.mean()
    out = np.empty_like(adj)
    out[order] = adj
    return out


def fig_slope(m, indicator, sex="Total", year_a=None, year_b=None, max_countries=20, direct_only=True):
    if year_a is None or year_b is None:
        pair = best_year_pair(m, indicator, sex, direct_only)
        if pair is None:
            return empty(f"No two years share enough countries for {short(indicator, sex)}.", "Slope chart")
        year_a, year_b = pair
    s = series(m, indicator, sex, direct_only)
    a = s[s["year"] == year_a].set_index("country")["value"]
    b = s[s["year"] == year_b].set_index("country")["value"]
    d = pd.DataFrame({"a": a, "b": b}).dropna()
    if len(d) < 3:
        return empty(f"Fewer than 3 countries have {short(indicator, sex)} in both {year_a} and {year_b}.", "Slope chart")
    total = len(d)
    d["change"] = d["b"] - d["a"]
    d = d.reindex(d["change"].abs().sort_values(ascending=False).index).head(max_countries)
    fig, ax = plt.subplots(figsize=(7.6, 0.3 * len(d) + 4.5))
    span = max(float(d[["a", "b"]].max().max() - d[["a", "b"]].min().min()), 1.0)
    la, lb = spread(d["a"], span * .04), spread(d["b"], span * .04)
    for k, (c, r) in enumerate(d.iterrows()):
        col = COLORS["Female"] if r["change"] > 0 else COLORS["Male"]
        ax.plot([0, 1], [r["a"], r["b"]], color=col, lw=1.4, marker="o", ms=4)
        ax.plot([0, -.04], [r["a"], la[k]], color="#bbbbbb", lw=.6)
        ax.plot([1, 1.04], [r["b"], lb[k]], color="#bbbbbb", lw=.6)
        ax.text(-.05, la[k], f"{c} {r['a']:.1f}", ha="right", va="center", fontsize=7.5)
        ax.text(1.05, lb[k], f"{r['b']:.1f} {c}", ha="left", va="center", fontsize=7.5)
    ax.set_xlim(-.55, 1.55)
    ax.set_xticks([0, 1], [str(year_a), str(year_b)])
    ax.set_ylabel("Rate (%)")
    ax.grid(False)
    up = int((d["change"] > 0).sum())
    cap = (f"{total} countries report {short(indicator, sex)} in both {year_a} and {year_b}. Among the {len(d)} shown, {up} have a higher value in {year_b} (orange) and {len(d) - up} a lower value (blue). "
           f"Changes are in percentage points.")
    return Chart(finish(fig, note(f"{year_a} vs {year_b}", sex, total, total, extra=f"{len(d)} largest changes shown" if total > len(d) else None), f"{short(indicator, sex)}: change between {year_a} and {year_b}"), cap, d.reset_index(names="country"))


def pivot_years(m, indicator, sex, direct_only=True):
    s = series(m, indicator, sex, direct_only)
    return s.pivot_table(index="country", columns="year", values="value", aggfunc="first")


def fig_heatmap(m, indicator, sex="Total", max_rows=40, direct_only=True):
    p = pivot_years(m, indicator, sex, direct_only)
    if p.empty:
        return empty(f"No data for {short(indicator, sex)}.", "Country-year heatmap")
    p = p.reindex(columns=range(int(p.columns.min()), int(p.columns.max()) + 1))
    p = p.loc[p.notna().sum(axis=1).sort_values(ascending=False).head(max_rows).index]
    p = p.loc[p.mean(axis=1).sort_values(ascending=False).index]
    cmap = plt.get_cmap("viridis").copy()
    cmap.set_bad("white")
    fig, ax = plt.subplots(figsize=(11, 0.24 * len(p) + 2.4))
    im = ax.imshow(np.ma.masked_invalid(p.to_numpy(float)), aspect="auto", cmap=cmap, interpolation="nearest")
    ax.set_yticks(range(len(p)), p.index, fontsize=8)
    yrs = list(p.columns)
    ax.set_xticks([i for i, y in enumerate(yrs) if y % 5 == 0], [y for y in yrs if y % 5 == 0])
    ax.grid(False)
    fig.colorbar(im, ax=ax, label="Rate (%)", shrink=.8)
    nobs = int(p.notna().sum().sum())
    cap = (f"{len(p)} countries with the most observations for {short(indicator, sex)}, sorted by average value. Blank (white) cells mean no observation was reported; they are not zero.")
    return Chart(finish(fig, note(f"{yrs[0]}–{yrs[-1]}", sex, nobs, len(p), extra="blank = no observation"), f"{short(indicator, sex)} by country and year"), cap, p.reset_index())


def fig_availability(m, indicator, sex="Total", max_rows=60):
    direct = pivot_years(m, indicator, sex, True)
    state = direct.notna().astype(int)
    if indicator == "nonformal" and sex == "Total":
        allv = pivot_years(m, indicator, sex, False)
        state = state.reindex(index=allv.index, columns=allv.columns).fillna(0)
        state = state.mask((allv.notna()) & (state == 0), 2)
    if state.empty:
        return empty(f"No data for {short(indicator, sex)}.", "Data availability")
    state = state.reindex(columns=range(int(state.columns.min()), int(state.columns.max()) + 1)).fillna(0)
    cover = (state > 0).sum(axis=1)
    state = state.loc[cover.sort_values(ascending=False).head(max_rows).index]
    fig, ax = plt.subplots(figsize=(11, 0.2 * len(state) + 2.4))
    cmap = ListedColormap(["#eeeeee", "#1f77b4", "#d97b29"])
    ax.imshow(state.to_numpy(), aspect="auto", cmap=cmap, vmin=0, vmax=2, interpolation="nearest")
    ax.set_yticks(range(len(state)), state.index, fontsize=7)
    yrs = list(state.columns)
    ax.set_xticks([i for i, y in enumerate(yrs) if y % 5 == 0], [y for y in yrs if y % 5 == 0])
    ax.grid(False)
    from matplotlib.patches import Patch
    handles = [Patch(color="#1f77b4", label="observed"), Patch(color="#eeeeee", label="not observed")]
    if indicator == "nonformal" and sex == "Total":
        handles.insert(1, Patch(color="#d97b29", label="derived Total only"))
    ax.legend(handles=handles, frameon=False, loc="upper center", bbox_to_anchor=(.5, -.06), ncol=3)
    total_cty = int((pivot_years(m, indicator, sex, indicator != "nonformal" or sex != "Total").notna().sum(axis=1) > 0).sum())
    cap = (f"Each row is a country and each column a year. Coverage is uneven: the {len(state)} best-covered countries are shown out of {total_cty} with at least one observation for {short(indicator, sex)}.")
    return Chart(finish(fig, note(f"{yrs[0]}–{yrs[-1]}", sex, int((state == 1).sum().sum()), len(state), unit="availability"), f"Data availability: {short(indicator, sex)}"), cap, state.reset_index())


def pick_bump_years(m, indicator, sex, direct_only=True, k=4):
    s = series(m, indicator, sex, direct_only)
    sets = s.groupby("year")["country"].apply(set)
    cand = sets.apply(len).sort_values(ascending=False).head(10).index.tolist()
    best = None
    for combo in combinations(sorted(cand), min(k, len(cand))):
        if all(b - a >= 2 for a, b in zip(combo, combo[1:])):
            n = len(set.intersection(*[sets[y] for y in combo]))
            if best is None or n > best[0]:
                best = (n, combo)
    return list(best[1]) if best and best[0] >= 5 else None


def fig_bump(m, indicator, sex="Total", years=None, max_countries=12, direct_only=True):
    years = years or pick_bump_years(m, indicator, sex, direct_only)
    if not years:
        return empty(f"No set of years shares enough countries for {short(indicator, sex)}.", "Bump chart")
    s = series(m, indicator, sex, direct_only)
    p = s[s["year"].isin(years)].pivot_table(index="country", columns="year", values="value", aggfunc="first").dropna()
    if len(p) < 4:
        return empty("Fewer than 4 countries are observed in every selected year.", "Bump chart")
    ranks = p.rank(ascending=False, method="min")
    total = len(p)
    move = (ranks.max(axis=1) - ranks.min(axis=1)).sort_values(ascending=False).head(max_countries).index
    r = ranks.loc[move]
    fig, ax = plt.subplots(figsize=(8.5, 0.34 * len(r) + 3.2))
    xs = list(range(len(years)))
    for c in r.index:
        ax.plot(xs, r.loc[c].values, marker="o", ms=7, lw=1.6)
        ax.text(-.08, r.loc[c].iloc[0], c, ha="right", va="center", fontsize=8)
        ax.text(len(years) - 1 + .08, r.loc[c].iloc[-1], c, ha="left", va="center", fontsize=8)
    ax.invert_yaxis()
    ax.set_xticks(xs, [str(y) for y in years])
    ax.set_xlim(-1.2, len(years) - 1 + 1.2)
    ax.set_ylabel("Rank among common countries (1 = highest value)")
    ax.grid(axis="y", alpha=.2)
    cap = (f"Ranks of the {total} countries observed in all of {', '.join(map(str, years))}. The {len(r)} countries with the largest rank movement are shown. Ranks are only comparable "
           f"among this common set of countries, so they can change when a different set of years or countries is used.")
    return Chart(finish(fig, note(f"{years[0]}–{years[-1]}", sex, total * len(years), total, unit="rank", extra="common countries only"), f"{short(indicator, sex)}: rank changes over time"), cap, ranks.reset_index())


def fig_small_multiples(m, indicator, sex="Total", countries=None, ncols=4, max_panels=12, direct_only=True):
    countries = list(countries or top_countries(m, indicator, sex, max_panels, direct_only))[:max_panels]
    s = series(m, indicator, sex, direct_only)
    if not countries or s.empty:
        return empty(f"No data for {short(indicator, sex)}.", "Small multiples")
    nrows = int(np.ceil(len(countries) / ncols))
    fig, axs = plt.subplots(nrows, ncols, figsize=(3 * ncols + 1, 2.4 * nrows + 1), sharex=True, sharey=True, squeeze=False)
    rows = []
    for ax, c in zip(axs.ravel(), countries):
        d = s[s["country"] == c].sort_values("year")
        yy, vv = break_gaps(d["year"].tolist(), d["value"].tolist())
        ax.plot(yy, vv, marker="o", ms=3.5, lw=1.4, color=COLORS[indicator])
        ax.set_title(c, fontsize=9.5)
        rows.append(d)
    for ax in axs.ravel()[len(countries):]:
        ax.axis("off")
    for ax in axs[:, 0]:
        ax.set_ylabel("Rate (%)")
    cap = f"{short(indicator, sex)} for {len(countries)} countries with the most observations, drawn on the same axes so levels can be compared. Lines are not connected across gaps longer than {GAP_RULE} years."
    data = pd.concat(rows) if rows else pd.DataFrame()
    return Chart(finish(fig, note(f"{int(data['year'].min())}–{int(data['year'].max())}", sex, len(data), len(countries), extra="shared axes"), f"{short(indicator, sex)}: small multiples"), cap, data)


def fig_yoy(m, indicator, sex="Total", country=None, direct_only=True):
    s = series(m, indicator, sex, direct_only)
    if s.empty:
        return empty(f"No data for {short(indicator, sex)}.", "Year-over-year change")

    def pairs(d):
        d = d.sort_values("year")
        out = d.assign(change=d["value"].diff(), gap=d["year"].diff())
        return out[out["gap"] == 1]

    if country is None:
        counts = {c: len(pairs(g)) for c, g in s.groupby("country")}
        country = max(counts, key=counts.get)
    d = pairs(s[s["country"] == country])
    if d.empty:
        return empty(f"{country} has no consecutive-year observations for {short(indicator, sex)}.", "Year-over-year change")
    fig, ax = plt.subplots(figsize=(8.5, 4.2))
    ax.bar(d["year"], d["change"], color=[COLORS["Female"] if v > 0 else COLORS["Male"] for v in d["change"]], alpha=.85)
    ax.axhline(0, color="black", lw=.9)
    ax.set_xlabel("Year")
    ax.set_ylabel("Change from previous year (percentage points, pp)")
    ax.xaxis.set_major_locator(plt.MaxNLocator(integer=True, nbins=12))
    cap = (f"{country}: {len(d)} consecutive-year changes in {short(indicator, sex)}, in percentage points (not percent growth). Only pairs of adjacent years are shown. "
           f"The largest change is {d.loc[d['change'].abs().idxmax(), 'change']:+.1f} pp in {int(d.loc[d['change'].abs().idxmax(), 'year'])}.")
    return Chart(finish(fig, note(f"{int(d['year'].min())}–{int(d['year'].max())}", sex, len(d), 1, unit="pp (change)", extra="consecutive years only"), f"{country}: year-over-year change in {short(indicator, sex)}"), cap, d)


def fig_choropleth(m, indicator, sex="Total", year=None, direct_only=True):
    try:
        import plotly.express as px
    except ImportError:
        return Chart(None, "Install plotly (pip install plotly) to draw maps.", pd.DataFrame())
    s = series(m, indicator, sex, direct_only)
    if year is None:
        year = best_year(m, [(indicator, sex)], direct_only)
    d = s[(s["year"] == year)].copy()
    d["gender"] = sex
    n_all = len(d)
    d = d[d["iso3"].notna()]
    if d.empty:
        return Chart(None, f"No mappable countries for {short(indicator, sex)} in {year}.", pd.DataFrame())
    label = f"{INDICATORS[indicator]['label']} (%)"
    try:
        fig = px.choropleth(d, locations="iso3", color="value", hover_name="country", hover_data={"iso3": False, "year": True, "gender": True, "value": ":.1f"},
                            color_continuous_scale="Viridis", range_color=(0, float(max(d["value"].max(), 1))), labels={"value": label})
        fig.update_layout(title=f"{short(indicator, sex)}, {year} (n = {len(d)} countries; grey = no data)", margin=dict(l=0, r=0, t=50, b=0),
                          coloraxis_colorbar=dict(title="%"), geo=dict(showframe=False, showcoastlines=False, projection_type="natural earth"))
    except Exception as e:
        return Chart(None, f"The map could not be drawn: {e}", pd.DataFrame())
    cap = f"{n_all} countries report {short(indicator, sex)} in {year}; {len(d)} could be placed on the map. Countries without a value are grey, not zero."
    return Chart(fig, cap, d)
