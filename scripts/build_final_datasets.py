import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
IN = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT
OUT = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "final"
OUT.mkdir(parents=True, exist_ok=True)
KEY = ["country", "sex", "year"]
SEX_ORDER = {"Total": 0, "Male": 1, "Female": 2}

ISO = {
    "AFG": "Afghanistan",
    "AGO": "Angola",
    "ALB": "Albania",
    "ARE": "United Arab Emirates",
    "ARM": "Armenia",
    "ATG": "Antigua and Barbuda",
    "AUT": "Austria",
    "BEL": "Belgium",
    "BEN": "Benin",
    "BFA": "Burkina Faso",
    "BGD": "Bangladesh",
    "BGR": "Bulgaria",
    "BIH": "Bosnia and Herzegovina",
    "BOL": "Bolivia, Plurinational State of",
    "BRA": "Brazil",
    "BRB": "Barbados",
    "BRN": "Brunei Darussalam",
    "BTN": "Bhutan",
    "BWA": "Botswana",
    "CAN": "Canada",
    "CHE": "Switzerland",
    "CHL": "Chile",
    "CIV": "Côte d'Ivoire",
    "CMR": "Cameroon",
    "COD": "Congo, Democratic Republic of the",
    "COK": "Cook Islands",
    "COL": "Colombia",
    "CPV": "Cape Verde",
    "CRI": "Costa Rica",
    "CYP": "Cyprus",
    "CZE": "Czechia",
    "DEU": "Germany",
    "DJI": "Djibouti",
    "DNK": "Denmark",
    "DOM": "Dominican Republic",
    "ECU": "Ecuador",
    "EGY": "Egypt",
    "ESP": "Spain",
    "EST": "Estonia",
    "FIN": "Finland",
    "FJI": "Fiji",
    "FRA": "France",
    "FSM": "Micronesia, Federated States of",
    "GBR": "United Kingdom of Great Britain and Northern Ireland",
    "GHA": "Ghana",
    "GIN": "Guinea",
    "GMB": "Gambia",
    "GNB": "Guinea-Bissau",
    "GRC": "Greece",
    "GRD": "Grenada",
    "GTM": "Guatemala",
    "HND": "Honduras",
    "HRV": "Croatia",
    "HUN": "Hungary",
    "IND": "India",
    "IRL": "Ireland",
    "IRN": "Iran, Islamic Republic of",
    "IRQ": "Iraq",
    "ISL": "Iceland",
    "ISR": "Israel",
    "ITA": "Italy",
    "JAM": "Jamaica",
    "JPN": "Japan",
    "KAZ": "Kazakhstan",
    "KEN": "Kenya",
    "KHM": "Cambodia",
    "KIR": "Kiribati",
    "KOR": "Republic of Korea",
    "LAO": "Lao People's Democratic Republic",
    "LBN": "Lebanon",
    "LBR": "Liberia",
    "LTU": "Lithuania",
    "LUX": "Luxembourg",
    "LVA": "Latvia",
    "MDA": "Republic of Moldova",
    "MDV": "Maldives",
    "MEX": "Mexico",
    "MHL": "Marshall Islands",
    "MKD": "North Macedonia",
    "MLI": "Mali",
    "MLT": "Malta",
    "MNE": "Montenegro",
    "MOZ": "Mozambique",
    "MRT": "Mauritania",
    "MUS": "Mauritius",
    "MWI": "Malawi",
    "NER": "Niger",
    "NGA": "Nigeria",
    "NIC": "Nicaragua",
    "NIU": "Niue",
    "NLD": "Netherlands",
    "NOR": "Norway",
    "NRU": "Nauru",
    "NZL": "New Zealand",
    "PAK": "Pakistan",
    "PER": "Peru",
    "PLW": "Palau",
    "PNG": "Papua New Guinea",
    "POL": "Poland",
    "PRT": "Portugal",
    "PRY": "Paraguay",
    "ROU": "Romania",
    "RUS": "Russian Federation",
    "SAU": "Saudi Arabia",
    "SEN": "Senegal",
    "SGP": "Singapore",
    "SLB": "Solomon Islands",
    "SLE": "Sierra Leone",
    "SLV": "El Salvador",
    "SOM": "Somalia",
    "SRB": "Serbia",
    "STP": "Sao Tome and Principe",
    "SUR": "Suriname",
    "SVK": "Slovakia",
    "SVN": "Slovenia",
    "SWE": "Sweden",
    "TCD": "Chad",
    "TGO": "Togo",
    "THA": "Thailand",
    "TJK": "Tajikistan",
    "TKL": "Tokelau",
    "TLS": "Timor-Leste",
    "TON": "Tonga",
    "TUN": "Tunisia",
    "TUR": "Türkiye",
    "TUV": "Tuvalu",
    "TZA": "Tanzania, United Republic of",
    "UGA": "Uganda",
    "URY": "Uruguay",
    "USA": "United States of America",
    "VUT": "Vanuatu",
    "WLF": "Wallis and Futuna",
    "WSM": "Samoa",
    "ZMB": "Zambia"
}

neet_path = IN / "raw" / "NEET.csv" if (IN / "raw" / "NEET.csv").exists() else IN / "NEET.csv"
raw = pd.read_csv(neet_path)
neet = pd.DataFrame({
    "country": raw["ref_area.label"],
    "sex": raw["sex.label"],
    "year": raw["time"].astype(int),
    "neet_rate": raw["obs_value"].round(3),
    "data_type": np.where(raw["source.label"].str.contains("Modelled", case=False, na=False), "Modelled", "Survey"),
    "break_flag": (raw["obs_status.label"] == "Break in series").astype(int),
})

edu_path = IN / "raw" / "cleaned_education.xlsx" if (IN / "raw" / "cleaned_education.xlsx").exists() else IN / "cleaned_education.xlsx"
a = pd.read_excel(edu_path, sheet_name="All Education Data")
a = a.rename(columns={"Country/Area Code": "code", "Year": "year", "Participation Rate (%)": "rate",
                      "Education Type": "etype", "Sex": "sex"})
a["country"] = a["code"].map(ISO).fillna(a["code"])
a["area_type"] = np.where(a["code"].isin(ISO), "Country", "Aggregate")
a["sex"] = a["sex"].replace({"Not disaggregated by sex": "Total", "Both sexes": "Total"})

formal = a[a["etype"] == "Formal"].rename(columns={"rate": "formal"})
formal = formal[KEY + ["area_type", "formal"]]
nonformal = a[a["etype"] == "Non-formal"].rename(columns={"rate": "nonformal"})[KEY + ["area_type", "nonformal"]]
edu = formal.merge(nonformal, on=KEY + ["area_type"], how="outer")

wide = nonformal.pivot_table(index=["country", "year"], columns="sex", values="nonformal", aggfunc="first")
avg = ((wide["Male"] + wide["Female"]) / 2).rename("nf_avg").reset_index().assign(sex="Total")
edu = edu.merge(avg, on=KEY, how="left")
missing_total = (edu["sex"] == "Total") & edu["nonformal"].isna() & edu["nf_avg"].notna()
edu["nonformal_derived_flag"] = missing_total.astype(int)
edu["nonformal"] = edu["nonformal"].fillna(edu["nf_avg"]).round(3)
edu["formal"] = edu["formal"].round(3)
edu = edu.drop(columns="nf_avg")

order = {c: i for i, c in enumerate(a["country"].drop_duplicates())}
edu = (edu.assign(_c=edu["country"].map(order), _s=edu["sex"].map(SEX_ORDER))
          .sort_values(["_c", "year", "_s"], ascending=[True, False, True]).drop(columns=["_c", "_s"]))
edu = edu[KEY + ["formal", "nonformal", "area_type", "nonformal_derived_flag"]]

def ordered(d):
    return (d.assign(_c=d["country"].map(order), _s=d["sex"].map(SEX_ORDER))
             .sort_values(["_c", "year", "_s"], ascending=[True, False, True]).drop(columns=["_c", "_s"])
             .reset_index(drop=True))

n2 = neet.rename(columns={"neet_rate": "neet", "break_flag": "neet_break_flag"})[KEY + ["neet", "neet_break_flag"]]
joined = edu.merge(n2, on=KEY, how="left")
countries = joined[joined["area_type"] == "Country"]

neet_formal = countries.dropna(subset=["neet", "formal"])[KEY + ["neet", "formal", "neet_break_flag"]]
neet_nonformal = countries.dropna(subset=["neet", "nonformal"])[KEY + ["neet", "nonformal", "neet_break_flag", "nonformal_derived_flag"]]
neet_formal = ordered(neet_formal).astype({"neet_break_flag": int})
neet_nonformal = ordered(neet_nonformal).astype({"neet_break_flag": int})

neet.to_csv(OUT / "cleaned_neet.csv", index=False)
edu.to_csv(OUT / "cleaned_education.csv", index=False)
neet_formal.to_csv(OUT / "final_neet_formal.csv", index=False)
neet_nonformal.to_csv(OUT / "final_neet_nonformal.csv", index=False)
print(len(neet), len(edu), len(neet_formal), len(neet_nonformal))
