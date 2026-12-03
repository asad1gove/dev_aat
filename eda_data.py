from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

KEY = ["country", "sex", "year"]
SEXES = ["Total", "Male", "Female"]
NAME_FIXES = {"Naoero": "Nauru"}

INDICATORS = {
    "neet": {"col": "neet", "label": "NEET rate", "short": "NEET", "sexes": ["Total", "Male", "Female"]},
    "formal": {"col": "formal", "label": "Formal education participation", "short": "Formal education", "sexes": ["Total"]},
    "nonformal": {"col": "nonformal", "label": "Non-formal education and training participation", "short": "Non-formal training",
                  "sexes": ["Total", "Male", "Female"]},
}

ISO3 = {
    "Afghanistan": "AFG",
    "Albania": "ALB",
    "Algeria": "DZA",
    "Angola": "AGO",
    "Antigua and Barbuda": "ATG",
    "Argentina": "ARG",
    "Armenia": "ARM",
    "Aruba": "ABW",
    "Australia": "AUS",
    "Austria": "AUT",
    "Azerbaijan": "AZE",
    "Bangladesh": "BGD",
    "Barbados": "BRB",
    "Belarus": "BLR",
    "Belgium": "BEL",
    "Belize": "BLZ",
    "Benin": "BEN",
    "Bermuda": "BMU",
    "Bhutan": "BTN",
    "Bolivia, Plurinational State of": "BOL",
    "Bosnia and Herzegovina": "BIH",
    "Botswana": "BWA",
    "Brazil": "BRA",
    "Brunei Darussalam": "BRN",
    "Bulgaria": "BGR",
    "Burkina Faso": "BFA",
    "Burundi": "BDI",
    "Cambodia": "KHM",
    "Cameroon": "CMR",
    "Canada": "CAN",
    "Cape Verde": "CPV",
    "Chad": "TCD",
    "Chile": "CHL",
    "China": "CHN",
    "Colombia": "COL",
    "Comoros": "COM",
    "Congo": "COG",
    "Congo, Democratic Republic of the": "COD",
    "Cook Islands": "COK",
    "Costa Rica": "CRI",
    "Croatia": "HRV",
    "Curaçao": "CUW",
    "Cyprus": "CYP",
    "Czechia": "CZE",
    "Côte d'Ivoire": "CIV",
    "Denmark": "DNK",
    "Djibouti": "DJI",
    "Dominican Republic": "DOM",
    "Ecuador": "ECU",
    "Egypt": "EGY",
    "El Salvador": "SLV",
    "Equatorial Guinea": "GNQ",
    "Estonia": "EST",
    "Eswatini": "SWZ",
    "Ethiopia": "ETH",
    "Falkland Islands, Malvinas": "FLK",
    "Fiji": "FJI",
    "Finland": "FIN",
    "France": "FRA",
    "Gabon": "GAB",
    "Gambia": "GMB",
    "Georgia": "GEO",
    "Germany": "DEU",
    "Ghana": "GHA",
    "Greece": "GRC",
    "Grenada": "GRD",
    "Guatemala": "GTM",
    "Guernsey": "GGY",
    "Guinea": "GIN",
    "Guinea-Bissau": "GNB",
    "Guyana": "GUY",
    "Haiti": "HTI",
    "Honduras": "HND",
    "Hong Kong, China": "HKG",
    "Hungary": "HUN",
    "Iceland": "ISL",
    "India": "IND",
    "Indonesia": "IDN",
    "Iran, Islamic Republic of": "IRN",
    "Iraq": "IRQ",
    "Ireland": "IRL",
    "Israel": "ISR",
    "Italy": "ITA",
    "Jamaica": "JAM",
    "Japan": "JPN",
    "Jordan": "JOR",
    "Kazakhstan": "KAZ",
    "Kenya": "KEN",
    "Kiribati": "KIR",
    "Kyrgyzstan": "KGZ",
    "Lao People's Democratic Republic": "LAO",
    "Latvia": "LVA",
    "Lebanon": "LBN",
    "Lesotho": "LSO",
    "Liberia": "LBR",
    "Lithuania": "LTU",
    "Luxembourg": "LUX",
    "Macau, China": "MAC",
    "Madagascar": "MDG",
    "Malawi": "MWI",
    "Malaysia": "MYS",
    "Maldives": "MDV",
    "Mali": "MLI",
    "Malta": "MLT",
    "Marshall Islands": "MHL",
    "Mauritania": "MRT",
    "Mauritius": "MUS",
    "Mexico": "MEX",
    "Micronesia, Federated States of": "FSM",
    "Mongolia": "MNG",
    "Montenegro": "MNE",
    "Morocco": "MAR",
    "Mozambique": "MOZ",
    "Myanmar": "MMR",
    "Namibia": "NAM",
    "Nauru": "NRU",
    "Nepal": "NPL",
    "Netherlands": "NLD",
    "New Caledonia": "NCL",
    "New Zealand": "NZL",
    "Nicaragua": "NIC",
    "Niger": "NER",
    "Nigeria": "NGA",
    "Niue": "NIU",
    "North Macedonia": "MKD",
    "Norway": "NOR",
    "Oman": "OMN",
    "Pakistan": "PAK",
    "Palau": "PLW",
    "Palestine, State of": "PSE",
    "Panama": "PAN",
    "Papua New Guinea": "PNG",
    "Paraguay": "PRY",
    "Peru": "PER",
    "Philippines": "PHL",
    "Poland": "POL",
    "Portugal": "PRT",
    "Puerto Rico": "PRI",
    "Republic of Korea": "KOR",
    "Republic of Moldova": "MDA",
    "Romania": "ROU",
    "Russian Federation": "RUS",
    "Rwanda": "RWA",
    "Réunion": "REU",
    "Saint Lucia": "LCA",
    "Samoa": "WSM",
    "Sao Tome and Principe": "STP",
    "Saudi Arabia": "SAU",
    "Senegal": "SEN",
    "Serbia": "SRB",
    "Seychelles": "SYC",
    "Sierra Leone": "SLE",
    "Singapore": "SGP",
    "Slovakia": "SVK",
    "Slovenia": "SVN",
    "Solomon Islands": "SLB",
    "Somalia": "SOM",
    "South Africa": "ZAF",
    "South Sudan": "SSD",
    "Spain": "ESP",
    "Sri Lanka": "LKA",
    "Sudan": "SDN",
    "Suriname": "SUR",
    "Sweden": "SWE",
    "Switzerland": "CHE",
    "Tajikistan": "TJK",
    "Tanzania, United Republic of": "TZA",
    "Thailand": "THA",
    "Timor-Leste": "TLS",
    "Togo": "TGO",
    "Tokelau": "TKL",
    "Tonga": "TON",
    "Trinidad and Tobago": "TTO",
    "Tunisia": "TUN",
    "Tuvalu": "TUV",
    "Türkiye": "TUR",
    "Uganda": "UGA",
    "Ukraine": "UKR",
    "United Arab Emirates": "ARE",
    "United Kingdom of Great Britain and Northern Ireland": "GBR",
    "United States of America": "USA",
    "Uruguay": "URY",
    "Vanuatu": "VUT",
    "Venezuela, Bolivarian Republic of": "VEN",
    "Viet Nam": "VNM",
    "Wallis and Futuna": "WLF",
    "Yemen": "YEM",
    "Zambia": "ZMB",
    "Zimbabwe": "ZWE"
}


def build_master(neet_csv, edu_csv):
    n = pd.read_csv(neet_csv, encoding="utf-8-sig")
    e = pd.read_csv(edu_csv, encoding="utf-8-sig")
    n["country"] = n["country"].replace(NAME_FIXES)
    n_cty = n[(n["data_type"] == "Survey") & n["sex"].isin(SEXES)]
    n_cty = n_cty.rename(columns={"neet_rate": "neet", "break_flag": "neet_break_flag"})[KEY + ["neet", "neet_break_flag"]]
    e_cty = e[(e["area_type"] == "Country") & e["sex"].isin(SEXES)][KEY + ["formal", "nonformal", "nonformal_derived_flag"]]
    m = n_cty.merge(e_cty, on=KEY, how="outer")
    m["iso3"] = m["country"].map(ISO3)
    derived = m["nonformal_derived_flag"].fillna(0).astype(int)
    m["nonformal_direct"] = m["nonformal"].where(derived == 0)
    m["nonformal_derived_value"] = m["nonformal"].where(derived == 1)
    m = m.sort_values(["country", "year", "sex"]).reset_index(drop=True)
    n_aggr = n[n["data_type"] == "Modelled"]
    e_aggr = e[e["area_type"] == "Aggregate"]
    return m, {"neet_aggregates": n_aggr, "education_aggregates": e_aggr}


def load_master(folder=None):
    """Load cleaned NEET and education datasets from a directory or its `final/` subfolder."""
    if folder is None:
        root = Path(__file__).resolve().parent
        folder = root / "final" if (root / "final" / "cleaned_neet.csv").exists() else root
    else:
        folder = Path(folder)
        if not (folder / "cleaned_neet.csv").exists() and (folder / "final" / "cleaned_neet.csv").exists():
            folder = folder / "final"
    return build_master(folder / "cleaned_neet.csv", folder / "cleaned_education.csv")


def value_col(indicator, direct_only=True):
    if indicator == "nonformal":
        return "nonformal_direct" if direct_only else "nonformal"
    return INDICATORS[indicator]["col"]


def check_sex(indicator, sex):
    if sex not in INDICATORS[indicator]["sexes"]:
        raise ValueError(f"{INDICATORS[indicator]['label']} has no '{sex}' values in the current data")


def series(m, indicator, sex="Total", direct_only=True):
    check_sex(indicator, sex)
    col = value_col(indicator, direct_only)
    cols = ["country", "iso3", "year", col] + (["neet_break_flag"] if indicator == "neet" else [])
    s = m.loc[(m["sex"] == sex) & m[col].notna(), cols].rename(columns={col: "value"})
    if indicator == "nonformal" and sex == "Total" and not direct_only:
        s = s.merge(m.loc[m["sex"] == "Total", KEY[:1] + ["year", "nonformal_derived_flag"]], on=["country", "year"], how="left")
    return s.reset_index(drop=True)


def matched(m, x_spec, y_spec, lag=0, direct_only=True):
    xs = series(m, x_spec[0], x_spec[1], direct_only).rename(columns={"value": "x"})[["country", "iso3", "year", "x"]]
    ys = series(m, y_spec[0], y_spec[1], direct_only).rename(columns={"value": "y"})[["country", "year", "y"]]
    ys = ys.assign(year=ys["year"] - lag)
    return xs.merge(ys, on=["country", "year"], how="inner").sort_values(["country", "year"]).reset_index(drop=True)


def gender_pairs(m, indicator, direct_only=True):
    male = series(m, indicator, "Male", direct_only).rename(columns={"value": "male"})[["country", "iso3", "year", "male"]]
    female = series(m, indicator, "Female", direct_only).rename(columns={"value": "female"})[["country", "year", "female"]]
    d = male.merge(female, on=["country", "year"], how="inner")
    d["gap"] = d["female"] - d["male"]
    return d.sort_values(["country", "year"]).reset_index(drop=True)


def gap_vs_gap(m, direct_only=True):
    a = gender_pairs(m, "nonformal", direct_only).rename(columns={"gap": "x", "male": "x_male", "female": "x_female"})
    b = gender_pairs(m, "neet", direct_only).rename(columns={"gap": "y", "male": "y_male", "female": "y_female"})
    return a[["country", "iso3", "year", "x", "x_male", "x_female"]].merge(
        b[["country", "year", "y", "y_male", "y_female"]], on=["country", "year"], how="inner")


def coverage_by_year(m, indicator, sex="Total", direct_only=True):
    s = series(m, indicator, sex, direct_only)
    return s.groupby("year")["country"].nunique().rename("countries")


def best_year(m, specs, direct_only=True, min_year=2000):
    frames = [series(m, i, s, direct_only)[["country", "year"]].assign(k=1) for i, s in specs]
    d = frames[0]
    for f in frames[1:]:
        d = d.merge(f, on=["country", "year"])
    counts = d[d["year"] >= min_year].groupby("year")["country"].nunique()
    if counts.empty:
        return None
    top = counts[counts == counts.max()]
    return int(top.index.max())


def corr_stats(df, n_boot=1000, seed=42):
    out = {"n": int(len(df)), "countries": int(df["country"].nunique()), "ok": False}
    if out["n"] < 8 or out["countries"] < 5:
        return out
    x, y = df["x"].to_numpy(float), df["y"].to_numpy(float)
    if x.std() == 0 or y.std() == 0:
        return out
    reg = stats.linregress(x, y)
    out.update(ok=True, pearson=float(np.corrcoef(x, y)[0, 1]), spearman=float(stats.spearmanr(x, y)[0]),
               slope=float(reg.slope), intercept=float(reg.intercept), r2=float(reg.rvalue ** 2))
    groups = [(g["x"].to_numpy(float), g["y"].to_numpy(float)) for _, g in df.groupby("country")]
    rng = np.random.default_rng(seed)
    k = len(groups)
    p, s = [], []
    for _ in range(n_boot):
        idx = rng.integers(0, k, k)
        bx = np.concatenate([groups[i][0] for i in idx])
        by = np.concatenate([groups[i][1] for i in idx])
        if bx.std() == 0 or by.std() == 0:
            continue
        p.append(np.corrcoef(bx, by)[0, 1])
        s.append(stats.spearmanr(bx, by)[0])
    out["pearson_ci"] = tuple(np.percentile(p, [2.5, 97.5])) if p else (np.nan, np.nan)
    out["spearman_ci"] = tuple(np.percentile(s, [2.5, 97.5])) if s else (np.nan, np.nan)
    last = df.sort_values("year").groupby("country").tail(1)
    out["latest_n"] = int(len(last))
    out["latest_spearman"] = float(stats.spearmanr(last["x"], last["y"])[0]) if len(last) >= 8 else np.nan
    return out


def describe_table(m, direct_only=True):
    rows = []
    for ind, cfg in INDICATORS.items():
        for sex in cfg["sexes"]:
            s = series(m, ind, sex, direct_only)
            if s.empty:
                continue
            v = s["value"]
            rows.append({"indicator": cfg["short"], "gender": sex, "observations": len(v), "countries": s["country"].nunique(),
                         "years": f"{s['year'].min()}–{s['year'].max()}", "mean": v.mean(), "median": v.median(), "std": v.std(),
                         "min": v.min(), "p10": v.quantile(.1), "p25": v.quantile(.25), "p75": v.quantile(.75),
                         "p90": v.quantile(.9), "max": v.max()})
    return pd.DataFrame(rows).round(2)


def describe_by_year(m, indicator, sex="Total", direct_only=True):
    s = series(m, indicator, sex, direct_only)
    g = s.groupby("year")["value"]
    return pd.DataFrame({"countries": g.size(), "mean": g.mean(), "median": g.median(), "std": g.std(),
                         "min": g.min(), "max": g.max()}).round(2).reset_index()


def quality_summary(m):
    rows = []
    for ind, cfg in INDICATORS.items():
        for sex in cfg["sexes"]:
            col = cfg["col"]
            s = m[(m["sex"] == sex) & m[col].notna()]
            row = {"indicator": cfg["short"], "gender": sex, "observations": len(s), "countries": s["country"].nunique(),
                   "first_year": int(s["year"].min()) if len(s) else None, "last_year": int(s["year"].max()) if len(s) else None}
            if ind == "nonformal":
                row["derived_values"] = int(s["nonformal_derived_flag"].fillna(0).sum())
                row["directly_reported"] = len(s) - row["derived_values"]
            if ind == "neet":
                row["break_in_series"] = int(s["neet_break_flag"].fillna(0).sum())
            rows.append(row)
    return pd.DataFrame(rows)


def validate_master(m, aggregates):
    msgs = []
    assert not m.duplicated(KEY).any(), "duplicate country, sex, year rows"
    msgs.append("No duplicate country, sex, year rows")
    assert m.loc[m["sex"] != "Total", "formal"].isna().all(), "formal education has Male/Female values"
    msgs.append("Formal education has no Male/Female values, so no gender filter is offered for it")
    names = set(aggregates["neet_aggregates"]["country"]) | set(aggregates["education_aggregates"]["country"])
    assert not (set(m["country"]) & names), "aggregate names found in country-level master"
    msgs.append("No regional, income-group or world aggregates in the country-level master")
    assert not any("unemploy" in c.lower() for c in m.columns), "unemployment column present"
    msgs.append("No unemployment columns")
    d = m[m["nonformal_derived_flag"].fillna(0) == 1]
    assert d["nonformal_direct"].isna().all() and (d["sex"] == "Total").all(), "derived values leak into direct column"
    msgs.append("Derived non-formal Total values are kept out of the direct-only series")
    return msgs
