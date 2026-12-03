"""Lagged and first-difference EDA: does an increase in education predict a future decrease in NEET?"""

import sys
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from eda_data import corr_stats, load_master, series
from eda_charts import COLORS, finish, note
OUT_FIG = ROOT / "eda_output" / "figures"
OUT_DATA = ROOT / "eda_output" / "data"
OUT_TBL = ROOT / "eda_output" / "tables"
for d in (OUT_FIG, OUT_DATA, OUT_TBL):
    d.mkdir(parents=True, exist_ok=True)


def lagged_changes(m, edu_ind, edu_sex, neet_sex, edu_step=1, neet_horizon=1, direct_only=True):
    """Build country-year pairs of (edu(t) - edu(t - edu_step)) vs (neet(t + neet_horizon) - neet(t))."""
    e = series(m, edu_ind, edu_sex, direct_only)[["country", "year", "value"]].rename(columns={"value": "edu_t"})
    n = series(m, "neet", neet_sex, direct_only)[["country", "year", "value"]].rename(columns={"value": "neet_t"})

    e_prev = e.assign(year=e["year"] + edu_step).rename(columns={"edu_t": "edu_prev"})
    de = e.merge(e_prev, on=["country", "year"], how="inner")
    de["x"] = de["edu_t"] - de["edu_prev"]

    n_fut = n.assign(year=n["year"] - neet_horizon).rename(columns={"neet_t": "neet_fut"})
    dn = n.merge(n_fut, on=["country", "year"], how="inner")
    dn["y"] = dn["neet_fut"] - dn["neet_t"]

    df = de[["country", "year", "edu_prev", "edu_t", "x"]].merge(
        dn[["country", "year", "neet_t", "neet_fut", "y"]], on=["country", "year"], how="inner"
    )
    return df.sort_values(["country", "year"]).reset_index(drop=True)


def lagged_levels(m, edu_ind, edu_sex, neet_sex, horizon=1, direct_only=True):
    """Build country-year pairs of edu(t) vs neet(t + horizon)."""
    e = series(m, edu_ind, edu_sex, direct_only)[["country", "year", "value"]].rename(columns={"value": "x"})
    n = series(m, "neet", neet_sex, direct_only).assign(year=lambda d: d["year"] - horizon)[["country", "year", "value"]].rename(columns={"value": "y"})
    return e.merge(n, on=["country", "year"], how="inner").sort_values(["country", "year"]).reset_index(drop=True)


def summarize_stats(df, label):
    st = corr_stats(df, n_boot=1000, seed=42)
    row = {"analysis": label, "n": st["n"], "countries": st["countries"], "ok": st["ok"]}
    if st["ok"]:
        inc = df[df["x"] > 0]["y"]
        dec = df[df["x"] < 0]["y"]
        row.update({
            "pearson_r": round(st["pearson"], 3),
            "pearson_ci_low": round(st["pearson_ci"][0], 3),
            "pearson_ci_high": round(st["pearson_ci"][1], 3),
            "spearman_rho": round(st["spearman"], 3),
            "spearman_ci_low": round(st["spearman_ci"][0], 3),
            "spearman_ci_high": round(st["spearman_ci"][1], 3),
            "slope": round(st["slope"], 3),
            "r2": round(st["r2"], 3),
            "pct_neet_drop_when_edu_up": round(float((inc < 0).mean() * 100), 1) if len(inc) else np.nan,
            "median_dneet_when_edu_up": round(float(inc.median()), 3) if len(inc) else np.nan,
            "pct_neet_drop_when_edu_down": round(float((dec < 0).mean() * 100), 1) if len(dec) else np.nan,
            "median_dneet_when_edu_down": round(float(dec.median()), 3) if len(dec) else np.nan,
        })
    return row, st


def main():
    m, _ = load_master()
    summary = []

    # 1. Lagged levels: edu(t) -> neet(t + k)
    fig, axs = plt.subplots(2, 3, figsize=(13.5, 8.2))
    level_specs = [
        ("formal", "Total", "Total", 1, "Formal(t) vs NEET(t+1)"),
        ("formal", "Total", "Total", 2, "Formal(t) vs NEET(t+2)"),
        ("formal", "Total", "Total", 3, "Formal(t) vs NEET(t+3)"),
        ("nonformal", "Total", "Total", 1, "Non-formal(t) vs NEET(t+1)"),
        ("nonformal", "Male", "Male", 1, "Non-formal Male(t) vs NEET Male(t+1)"),
        ("nonformal", "Female", "Female", 1, "Non-formal Female(t) vs NEET Female(t+1)"),
    ]
    for ax, (ei, es, ns, h, ttl) in zip(axs.ravel(), level_specs):
        d = lagged_levels(m, ei, es, ns, horizon=h)
        row, st = summarize_stats(d, f"level_{ei}_{es}_lag{h}")
        summary.append(row)
        if st["ok"]:
            ax.scatter(d["x"], d["y"], s=18, alpha=0.5, color=COLORS[ei])
            xs = np.linspace(d["x"].min(), d["x"].max(), 50)
            ax.plot(xs, st["intercept"] + st["slope"] * xs, color="black", lw=1.8)
            ax.text(0.97, 0.96, f"n={st['n']} ({st['countries']} cty)\nr={st['pearson']:.2f}, ρ={st['spearman']:.2f}",
                    transform=ax.transAxes, ha="right", va="top", fontsize=8,
                    bbox=dict(boxstyle="round", fc="white", ec="#cccccc", alpha=0.9))
        ax.set_title(ttl, fontsize=10)
        ax.set_xlabel(f"{ei.capitalize()} ({es}) in year t (%)")
        ax.set_ylabel(f"NEET ({ns}) in year t+{h} (%)")
    finish(fig, note("all available", "Total / Male / Female", extra="lagged levels; associations only"), "Lagged Levels: Education Participation (t) vs Future NEET Rate (t+k)")
    fig.savefig(OUT_FIG / "12_lag_level_vs_future_neet.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # 2. Change vs Future Change: d_edu(t-step -> t) vs d_neet(t -> t+horizon)
    fig, axs = plt.subplots(2, 3, figsize=(13.5, 8.2))
    change_specs = [
        ("formal", "Total", "Total", 1, 1, "ΔFormal (1y) vs ΔNEET (t→t+1)"),
        ("formal", "Total", "Total", 1, 2, "ΔFormal (1y) vs ΔNEET (t→t+2)"),
        ("formal", "Total", "Total", 1, 3, "ΔFormal (1y) vs ΔNEET (t→t+3)"),
        ("formal", "Total", "Total", 2, 2, "ΔFormal (2y) vs ΔNEET (t→t+2)"),
        ("nonformal", "Male", "Male", 1, 1, "ΔNon-formal Male (1y) vs ΔNEET Male (t→t+1)"),
        ("nonformal", "Female", "Female", 1, 1, "ΔNon-formal Female (1y) vs ΔNEET Female (t→t+1)"),
    ]
    change_frames = {}
    for ax, (ei, es, ns, step, h, ttl) in zip(axs.ravel(), change_specs):
        d = lagged_changes(m, ei, es, ns, edu_step=step, neet_horizon=h)
        key = f"change_{ei}_{es}_step{step}_h{h}"
        change_frames[key] = d
        row, st = summarize_stats(d, key)
        summary.append(row)
        ax.axhline(0, color="#888888", lw=0.8, ls="--")
        ax.axvline(0, color="#888888", lw=0.8, ls="--")
        if st["ok"]:
            ax.scatter(d["x"], d["y"], s=18, alpha=0.55, color=COLORS[ei])
            xs = np.linspace(d["x"].min(), d["x"].max(), 50)
            ax.plot(xs, st["intercept"] + st["slope"] * xs, color="black", lw=1.8)
            ax.text(0.97, 0.96,
                    f"n={st['n']} ({st['countries']} cty)\nr={st['pearson']:.2f} [{st['pearson_ci'][0]:.2f}, {st['pearson_ci'][1]:.2f}]\nρ={st['spearman']:.2f}, slope={st['slope']:.2f}",
                    transform=ax.transAxes, ha="right", va="top", fontsize=7.8,
                    bbox=dict(boxstyle="round", fc="white", ec="#cccccc", alpha=0.9))
        else:
            ax.text(0.5, 0.5, f"Insufficient pairs (n={len(d)})", ha="center", va="center", transform=ax.transAxes)
        ax.set_title(ttl, fontsize=10)
        ax.set_xlabel(f"Δ{ei.capitalize()} ({es}, t-{step}→t, pp)")
        ax.set_ylabel(f"Future ΔNEET ({ns}, t→t+{h}, pp)")
    finish(fig, note("all available", "Total / Male / Female", extra="within-country changes (percentage points)"), "Change-vs-Future-Change: Education Increase vs Future NEET Change")
    fig.savefig(OUT_FIG / "13_edu_increase_vs_future_neet_change.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    # Save primary 1y->1y change dataset
    change_frames["change_formal_Total_step1_h1"].to_csv(OUT_DATA / "13_change_formal_1y_vs_neet_1y.csv", index=False)

    # 3. Direction comparison & correlation summary across horizons
    fig, axs = plt.subplots(1, 2, figsize=(12.5, 4.8))
    # Left: Boxplot of future dNEET (t->t+1, t->t+2, t->t+3) when Formal education increased vs decreased
    box_data, box_labels, box_colors = [], [], []
    for h in [1, 2, 3]:
        d = change_frames[f"change_formal_Total_step1_h{h}"]
        up = d[d["x"] > 0]["y"].dropna()
        dn = d[d["x"] < 0]["y"].dropna()
        box_data.extend([up, dn])
        box_labels.extend([f"Edu ↑\n(t+{h})\nn={len(up)}", f"Edu ↓\n(t+{h})\nn={len(dn)}"])
        box_colors.extend(["#2a9d8f", "#c0392b"])
    bp = axs[0].boxplot(box_data, patch_artist=True, widths=0.55, showfliers=False,
                        medianprops=dict(color="black", lw=1.8))
    for p, c in zip(bp["boxes"], box_colors):
        p.set(facecolor=c, alpha=0.65)
    axs[0].axhline(0, color="black", lw=0.9, ls="--")
    axs[0].set_xticks(range(1, 7), box_labels, fontsize=8.5)
    axs[0].set_ylabel("Future change in NEET (pp)")
    axs[0].set_title("Future ΔNEET when Formal Education Increased vs Decreased\n(outliers omitted for clarity; medians annotated)")
    for i, vals in enumerate(box_data, start=1):
        med = float(np.median(vals))
        axs[0].text(i, med - 0.25, f"{med:+.2f}", ha="center", va="top", fontsize=7.8, fontweight="bold",
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))

    # Right: Spearman rho + 95% bootstrap CI across horizons
    sub_df = pd.DataFrame([r for r in summary if r.get("ok") and r["analysis"].startswith("change_formal_Total_step1")])
    if not sub_df.empty:
        horizons = [1, 2, 3]
        rhos = sub_df["spearman_rho"].to_numpy()
        lo = rhos - sub_df["spearman_ci_low"].to_numpy()
        hi = sub_df["spearman_ci_high"].to_numpy() - rhos
        axs[1].errorbar(horizons, rhos, yerr=[lo, hi], fmt="o-", color=COLORS["formal"], lw=2, ms=7, capsize=5)
        axs[1].axhline(0, color="black", lw=0.9, ls="--")
        axs[1].set_xticks(horizons, ["t+1 yr", "t+2 yrs", "t+3 yrs"])
        axs[1].set_ylim(-0.5, 0.5)
        axs[1].set_ylabel("Spearman ρ (with 95% country bootstrap CI)")
        axs[1].set_title("Correlation of 1-Year ΔFormal with Future ΔNEET")
    finish(fig, note("all available", "Total", extra="country-level block bootstrap 95% CI"), "Does an Education Increase Predict a Future NEET Decrease?")
    fig.savefig(OUT_FIG / "14_direction_future_neet_change.png", dpi=200, bbox_inches="tight")
    plt.close(fig)

    out_df = pd.DataFrame(summary)
    out_df.to_csv(OUT_TBL / "lag_change_analysis.csv", index=False)
    print(out_df.to_string(index=False))


if __name__ == "__main__":
    main()
