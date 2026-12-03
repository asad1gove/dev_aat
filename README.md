# Bridging the Gap: Youth, Education & Employment

End-to-end data preparation, exploratory data analysis (EDA), static figure/table generation, and interactive Streamlit dashboard analyzing youth NEET rates (ILOSTAT) alongside formal and non-formal education participation (UNESCO UIS).

## Project Structure
- `app.py` — Streamlit dashboard (6 pages, filters, CSV downloads, interactive maps)
- `eda_data.py` — builds the country-level master table and analysis helpers (matching, correlations, bootstrap intervals, statistics)
- `eda_charts.py` — reusable matplotlib and plotly chart functions
- `AAT_Project_Report.docx` — final formatted AAT project report
- `raw/` — raw source data (`NEET.csv`, `formal_education.csv`, `nonformal_education.csv`, `cleaned_education.xlsx`)
- `final/` — cleaned and paired output datasets (`cleaned_neet.csv`, `cleaned_education.csv`, `final_neet_formal.csv`, `final_neet_nonformal.csv`)
- `scripts/`
  - `build_final_datasets.py` — builds the cleaned and paired CSVs in `final/`
  - `generate_all_charts.py` — writes all charts, chart CSVs, summary tables, interactive HTML maps, and `insights.md` to `eda_output/`
  - `eda_lag_analysis.py` — lagged levels & within-country change analysis (`ΔEducation` vs. future `ΔNEET`)
  - `smoke_test_app.py` — runs every dashboard page with a stand-in for Streamlit
- `eda_output/` — generated figures, chart data CSVs, summary tables, maps, and `insights.md`

## Setup & Run
```powershell
pip install -r requirements.txt

# 1. Build cleaned and final datasets into final/
python scripts/build_final_datasets.py

# 2. Generate all EDA figures, tables, maps, and insights into eda_output/
python scripts/generate_all_charts.py
python scripts/eda_lag_analysis.py

# 3. Verify the dashboard pages
python scripts/smoke_test_app.py

# 4. Launch the interactive Streamlit dashboard
python -m streamlit run app.py
```

## Notebook Use
```python
from eda_data import load_master
import eda_charts as C

m, aggregates = load_master()
C.fig_scatter(m, ("formal", "Total"), ("neet", "Total")).fig
```

## Analytical Rules Built In
- Unemployment is not used.
- Aggregates (regions, income groups, World) are excluded from all country-level charts and correlations.
- Comparisons are matched on country and year (and gender where relevant).
- Non-formal Total uses directly reported values; derived values only appear when the sensitivity option is enabled.
- Missing values are never treated as zero, interpolated, or connected across gaps longer than 3 years.
- Correlations include country-level block bootstrap confidence intervals.
