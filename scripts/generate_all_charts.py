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


save("01_histograms_Total", C.fig_histograms(m, "Total"))
save("02_boxplots", C.fig_boxplots(m))

save("03_dumbbell_neet", C.fig_dumbbell(m, "neet", max_countries=20))
save("04_gender_gap_neet", C.fig_gender_gap(m, "neet", max_countries=20))

save("05_rank_neet_total", C.fig_rank(m, "neet", "Total"))
save("05_rank_formal_total", C.fig_rank(m, "formal", "Total"))

for ind, sx in [("neet", "Total"), ("formal", "Total")]:
    ch = C.fig_choropleth(m, ind, sx)
    if ch.fig is not None:
        ch.fig.write_html(OUT / "maps" / f"06_map_{ind}_{sx.lower()}.html")
        insights.extend([f"## 06_map_{ind}_{sx.lower()}", "", ch.caption, ""])
        print("done: map", ind, sx)
    else:
        print("map skipped:", ch.caption)

save("07_coverage_trend_total", C.fig_coverage_trend(m, "Total"))
save("07_gender_trends", C.fig_gender_trends(m))

save("08_scatter_formal_vs_neet", C.fig_scatter(m, ("formal", "Total"), ("neet", "Total")))
save("08_scatter_nonformal_vs_neet_female", C.fig_scatter(m, ("nonformal", "Female"), ("neet", "Female")))
save("08_scatter_nonformal_direct_total_vs_neet", C.fig_scatter(m, ("nonformal", "Total"), ("neet", "Total")))

save("09_quadrant_formal_neet", C.fig_quadrant(m, ("formal", "Total"), ("neet", "Total")))

save("10_heatmap_neet_total", C.fig_heatmap(m, "neet", "Total", max_rows=25))
save("10_availability_nonformal_total", C.fig_availability(m, "nonformal", "Total", max_rows=25))

if summary_rows:
    pd.DataFrame(summary_rows).to_csv(OUT / "tables" / "relationship_statistics.csv", index=False)
(OUT / "insights.md").write_text("\n".join(insights), encoding="utf-8")
print("all outputs written to", OUT.resolve())
