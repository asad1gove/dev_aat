# Chart insights

Associations only; no causal claims.

## Validation checks

- No duplicate country, sex, year rows
- Formal education has no Male/Female values, so no gender filter is offered for it
- No regional, income-group or world aggregates in the country-level master
- No unemployment columns
- Derived non-formal Total values are kept out of the direct-only series

## 01_histograms_Total

Distribution of country-level observations. NEET (Total): median 16.4%, mean 17.8%, range 1.4–68.7%, skewness 0.9; Formal education (Total): median 58.6%, mean 56.9%, range 20.6–83.8%, skewness -0.5; Non-formal training (Total): median 42.3%, mean 43.5%, range 15.3–68.1%, skewness -0.1. Observations from the same country in different years are pooled, so they are not independent.

![01_histograms_Total](figures/01_histograms_Total.png)

## 02_boxplots

Medians and spread by gender and by education type. NEET median Male 12.7% vs Female 18.3%; Non-formal training median Male 6.2% vs Female 7.1%; Total formal median 68.4% vs directly reported non-formal 45.7%. The two education percentages overlap and are not shares of a 100% total.

![02_boxplots](figures/02_boxplots.png)

## 03_dumbbell_neet

Male and Female NEET in 2019 for countries reporting both. The largest Female-minus-Male difference is in Pakistan (+44.9 percentage points); 20 of 122 countries with the largest gaps shown.

![03_dumbbell_neet](figures/03_dumbbell_neet.png)

## 04_gender_gap_neet

Female minus Male NEET in 2019. Female values are higher in 20 of the 20 countries shown (median gap +22.7 pp, all 122 reporting countries: +4.8 pp).

![04_gender_gap_neet](figures/04_gender_gap_neet.png)

## 05_rank_neet_total

Of 122 countries reporting NEET (Total) in 2019, Kiribati has the highest value (52.0%) and Japan the lowest (3.1%). Rankings only include countries that report in this year.

![05_rank_neet_total](figures/05_rank_neet_total.png)

## 05_rank_formal_total

Of 75 countries reporting Formal education (Total) in 2022, Portugal has the highest value (75.3%) and Niger the lowest (26.4%). Rankings only include countries that report in this year.

![05_rank_formal_total](figures/05_rank_formal_total.png)

## 06_map_neet_total

122 countries report NEET (Total) in 2019; 121 could be placed on the map. Countries without a value are grey, not zero.

## 06_map_formal_total

75 countries report Formal education (Total) in 2022; 75 could be placed on the map. Countries without a value are grey, not zero.

## 07_coverage_trend_total

Median and middle 50% of reporting countries by year, with the number of reporting countries below. Because the set of reporting countries changes from year to year, movements in the median can reflect which countries report as much as real change.

![07_coverage_trend_total](figures/07_coverage_trend_total.png)

## 07_gender_trends

Male and Female values for selected countries, using only years where both genders are available. Formal education is not available by gender and is therefore not shown. Some countries show near-zero non-formal values in some years and much higher values in others; this may reflect changes in survey coverage or definitions, so check the source before reading it as a real swing.

![07_gender_trends](figures/07_gender_trends.png)

## 08_scatter_formal_vs_neet

Across 1140 matched country-years from 129 countries, Formal education (Total) is negatively associated with NEET (Total) (Pearson r = -0.70, Spearman ρ = -0.70). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_scatter_formal_vs_neet](figures/08_scatter_formal_vs_neet.png)

## 08_scatter_nonformal_vs_neet_female

Across 321 matched country-years from 82 countries, Non-formal training (Female) is negatively associated with NEET (Female) (Pearson r = -0.30, Spearman ρ = -0.24). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_scatter_nonformal_vs_neet_female](figures/08_scatter_nonformal_vs_neet_female.png)

## 08_scatter_nonformal_direct_total_vs_neet

Across 59 matched country-years from 36 countries, Non-formal training (Total) is negatively associated with NEET (Total) (Pearson r = -0.39, Spearman ρ = -0.40). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_scatter_nonformal_direct_total_vs_neet](figures/08_scatter_nonformal_direct_total_vs_neet.png)

## 09_quadrant_formal_neet

In 2022, 74 countries report both indicators. The dashed lines are the medians of these countries (Formal education 60.1%, NEET 15.5%), not policy targets. 30 countries fall in the higher Formal education / lower NEET quadrant and 30 in the lower Formal education / higher NEET quadrant.

![09_quadrant_formal_neet](figures/09_quadrant_formal_neet.png)

## 10_heatmap_neet_total

25 countries with the most observations for NEET (Total), sorted by average value. Blank (white) cells mean no observation was reported; they are not zero.

![10_heatmap_neet_total](figures/10_heatmap_neet_total.png)

## 10_availability_nonformal_total

Each row is a country and each column a year. Coverage is uneven: the 25 best-covered countries are shown out of 78 with at least one observation for Non-formal training (Total).

![10_availability_nonformal_total](figures/10_availability_nonformal_total.png)
