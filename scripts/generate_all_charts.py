import sys
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import eda_charts as C
from eda_data import corr_stats, describe_by_year, describe_table, load_master, quality_summary, validate_master

warnings.filterwarnings("ignore")

DATA = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "final"
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "eda_output"
for sub in ["figures", "data", "tables", "maps"]:
    (OUT / sub).mkdir(parents=True, exist_ok=True)

m, aggregates = load_master(DATA)
checks = validate_master(m, aggregates)
m.to_csv(OUT / "tables" / "master_country_level.csv", index=False)
describe_table(m).to_csv(OUT / "tables" / "descriptive_statistics.csv", index=False)
quality_summary(m).to_csv(OUT / "tables" / "data_quality_summary.csv", index=False)
pd.concat([describe_by_year(m, i, s).assign(indicator=i, gender=s) for i, s in
           [("neet", "Total"), ("neet", "Male"), ("neet", "Female"), ("formal", "Total"), ("nonformal", "Male"), ("nonformal", "Female")]]
          ).to_csv(OUT / "tables" / "descriptive_statistics_by_year.csv", index=False)

insights = ["# Chart insights", "", "Associations only; no causal claims.", "", "## Validation checks", ""] + [f"- {c}" for c in checks] + [""]
summary_rows = []


def save(name, chart, stats_key=None):
    if chart.fig is not None:
        chart.fig.savefig(OUT / "figures" / f"{name}.png", dpi=200, bbox_inches="tight")
        plt.close(chart.fig)
    if len(chart.data):
        chart.data.to_csv(OUT / "data" / f"{name}.csv", index=False)
    insights.extend([f"## {name}", "", chart.caption, "", f"![{name}](figures/{name}.png)", ""])
    if chart.stats and chart.stats.get("ok"):
        summary_rows.append({"analysis": name, **{k: (round(v, 3) if isinstance(v, float) else v) for k, v in chart.stats.items() if k not in ("pearson_ci", "spearman_ci")},
                             "pearson_ci_low": round(chart.stats["pearson_ci"][0], 3), "pearson_ci_high": round(chart.stats["pearson_ci"][1], 3),
                             "spearman_ci_low": round(chart.stats["spearman_ci"][0], 3), "spearman_ci_high": round(chart.stats["spearman_ci"][1], 3)})
    print("done:", name)


for sx in ["Total", "Male", "Female"]:
    save(f"01_histograms_{sx}", C.fig_histograms(m, sx))
save("02_boxplots", C.fig_boxplots(m))

for ind in ["neet", "nonformal"]:
    save(f"03_dumbbell_{ind}", C.fig_dumbbell(m, ind))
    save(f"04_gender_gap_{ind}", C.fig_gender_gap(m, ind))

save("05_rank_neet_total", C.fig_rank(m, "neet", "Total"))
save("05_rank_formal_total", C.fig_rank(m, "formal", "Total"))
for sx in ["Male", "Female", "Total"]:
    save(f"05_rank_nonformal_{sx.lower()}", C.fig_rank(m, "nonformal", sx))

for ind, sx in [("neet", "Total"), ("neet", "Male"), ("neet", "Female"), ("formal", "Total"), ("nonformal", "Male"), ("nonformal", "Female")]:
    ch = C.fig_choropleth(m, ind, sx)
    if ch.fig is not None:
        ch.fig.write_html(OUT / "maps" / f"06_map_{ind}_{sx.lower()}.html")
        insights.extend([f"## 06_map_{ind}_{sx.lower()}", "", ch.caption, ""])
        print("done: map", ind, sx)
    else:
        print("map skipped:", ch.caption)

save("07_trends_total", C.fig_trends(m))
save("07_trends_male", C.fig_trends(m, sex="Male"))
save("07_trends_female", C.fig_trends(m, sex="Female"))
save("07_coverage_trend_total", C.fig_coverage_trend(m, "Total"))
save("07_coverage_trend_male", C.fig_coverage_trend(m, "Male"))
save("07_coverage_trend_female", C.fig_coverage_trend(m, "Female"))
save("07_gender_trends", C.fig_gender_trends(m))

save("08_scatter_formal_vs_neet", C.fig_scatter(m, ("formal", "Total"), ("neet", "Total")))
save("08_scatter_nonformal_vs_neet_male", C.fig_scatter(m, ("nonformal", "Male"), ("neet", "Male")))
save("08_scatter_nonformal_vs_neet_female", C.fig_scatter(m, ("nonformal", "Female"), ("neet", "Female")))
save("08_scatter_nonformal_direct_total_vs_neet", C.fig_scatter(m, ("nonformal", "Total"), ("neet", "Total")))
save("08_scatter_formal_vs_nonformal", C.fig_scatter(m, ("formal", "Total"), ("nonformal", "Total"), title="Non-formal vs formal participation (Total)"))
save("08_gender_gap_vs_gender_gap", C.fig_gap_relation(m))
save("08_lag_formal_t_vs_neet_t1", C.fig_scatter(m, ("formal", "Total"), ("neet", "Total"), lag=1))
save("08_lag_nonformal_t_vs_neet_t1", C.fig_scatter(m, ("nonformal", "Total"), ("neet", "Total"), lag=1))
save("08_sensitivity_nonformal_total_with_derived", C.fig_scatter(m, ("nonformal", "Total"), ("neet", "Total"), direct_only=False,
                                                                    title="Sensitivity: non-formal Total including derived values vs NEET"))

save("09_quadrant_formal_neet", C.fig_quadrant(m, ("formal", "Total"), ("neet", "Total")))
save("09_quadrant_nonformal_neet_male", C.fig_quadrant(m, ("nonformal", "Male"), ("neet", "Male")))
save("09_quadrant_nonformal_neet_female", C.fig_quadrant(m, ("nonformal", "Female"), ("neet", "Female")))

for ind, sx in [("neet", "Total"), ("formal", "Total"), ("nonformal", "Male"), ("nonformal", "Female")]:
    save(f"10_heatmap_{ind}_{sx.lower()}", C.fig_heatmap(m, ind, sx))
    save(f"10_availability_{ind}_{sx.lower()}", C.fig_availability(m, ind, sx))
save("10_availability_nonformal_total", C.fig_availability(m, "nonformal", "Total"))

for ind, sx in [("neet", "Total"), ("formal", "Total"), ("nonformal", "Female")]:
    save(f"11_slope_{ind}_{sx.lower()}", C.fig_slope(m, ind, sx))
    save(f"11_bump_{ind}_{sx.lower()}", C.fig_bump(m, ind, sx))
    save(f"11_small_multiples_{ind}_{sx.lower()}", C.fig_small_multiples(m, ind, sx))
    save(f"11_yoy_{ind}_{sx.lower()}", C.fig_yoy(m, ind, sx))

if summary_rows:
    pd.DataFrame(summary_rows).to_csv(OUT / "tables" / "relationship_statistics.csv", index=False)
(OUT / "insights.md").write_text("\n".join(insights), encoding="utf-8")
print("all outputs written to", OUT.resolve())
