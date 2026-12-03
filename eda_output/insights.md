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

## 01_histograms_Male

Distribution of country-level observations. NEET (Male): median 12.7%, mean 14.3%, range 1.7–86.8%, skewness 1.7; Formal education (Total): median 58.6%, mean 56.9%, range 20.6–83.8%, skewness -0.5; Non-formal training (Male): median 5.2%, mean 14.0%, range 0.0–71.9%, skewness 1.2. Observations from the same country in different years are pooled, so they are not independent.

![01_histograms_Male](figures/01_histograms_Male.png)

## 01_histograms_Female

Distribution of country-level observations. NEET (Female): median 18.3%, mean 21.4%, range 1.0–77.2%, skewness 0.9; Formal education (Total): median 58.6%, mean 56.9%, range 20.6–83.8%, skewness -0.5; Non-formal training (Female): median 6.3%, mean 14.9%, range 0.0–67.0%, skewness 1.2. Observations from the same country in different years are pooled, so they are not independent.

![01_histograms_Female](figures/01_histograms_Female.png)

## 02_boxplots

Medians and spread by gender and by education type. NEET median Male 12.7% vs Female 18.3%; Non-formal training median Male 6.2% vs Female 7.1%; Total formal median 68.4% vs directly reported non-formal 45.7%. The two education percentages overlap and are not shares of a 100% total.

![02_boxplots](figures/02_boxplots.png)

## 03_dumbbell_neet

Male and Female NEET in 2019 for countries reporting both. The largest Female-minus-Male difference is in Pakistan (+44.9 percentage points); 30 of 122 countries with the largest gaps shown.

![03_dumbbell_neet](figures/03_dumbbell_neet.png)

## 04_gender_gap_neet

Female minus Male NEET in 2019. Female values are higher in 40 of the 40 countries shown (median gap +15.2 pp, all 122 reporting countries: +4.8 pp).

![04_gender_gap_neet](figures/04_gender_gap_neet.png)

## 03_dumbbell_nonformal

Male and Female Non-formal training in 2023 for countries reporting both. The largest Female-minus-Male difference is in Armenia (+15.8 percentage points); 30 of 45 countries with the largest gaps shown.

![03_dumbbell_nonformal](figures/03_dumbbell_nonformal.png)

## 04_gender_gap_nonformal

Female minus Male Non-formal training in 2023. Female values are higher in 27 of the 40 countries shown (median gap +1.6 pp, all 45 reporting countries: +1.4 pp).

![04_gender_gap_nonformal](figures/04_gender_gap_nonformal.png)

## 05_rank_neet_total

Of 122 countries reporting NEET (Total) in 2019, Kiribati has the highest value (52.0%) and Japan the lowest (3.1%). Rankings only include countries that report in this year.

![05_rank_neet_total](figures/05_rank_neet_total.png)

## 05_rank_formal_total

Of 75 countries reporting Formal education (Total) in 2022, Portugal has the highest value (75.3%) and Niger the lowest (26.4%). Rankings only include countries that report in this year.

![05_rank_formal_total](figures/05_rank_formal_total.png)

## 05_rank_nonformal_male

Of 48 countries reporting Non-formal training (Male) in 2023, Norway has the highest value (70.0%) and Angola the lowest (0.0%). Rankings only include countries that report in this year.

![05_rank_nonformal_male](figures/05_rank_nonformal_male.png)

## 05_rank_nonformal_female

Of 46 countries reporting Non-formal training (Female) in 2023, Norway has the highest value (66.1%) and Honduras the lowest (0.2%). Rankings only include countries that report in this year.

![05_rank_nonformal_female](figures/05_rank_nonformal_female.png)

## 05_rank_nonformal_total

Of 28 countries reporting Non-formal training (Total) in 2023, Norway has the highest value (68.1%) and Republic of Korea the lowest (15.3%). Rankings only include countries that report in this year.

![05_rank_nonformal_total](figures/05_rank_nonformal_total.png)

## 06_map_neet_total

122 countries report NEET (Total) in 2019; 121 could be placed on the map. Countries without a value are grey, not zero.

## 06_map_neet_male

122 countries report NEET (Male) in 2019; 121 could be placed on the map. Countries without a value are grey, not zero.

## 06_map_neet_female

122 countries report NEET (Female) in 2019; 121 could be placed on the map. Countries without a value are grey, not zero.

## 06_map_formal_total

75 countries report Formal education (Total) in 2022; 75 could be placed on the map. Countries without a value are grey, not zero.

## 06_map_nonformal_male

48 countries report Non-formal training (Male) in 2023; 48 could be placed on the map. Countries without a value are grey, not zero.

## 06_map_nonformal_female

46 countries report Non-formal training (Female) in 2023; 46 could be placed on the map. Countries without a value are grey, not zero.

## 07_trends_total

Trends for Dominican Republic, Peru, Cyprus, Paraguay, Costa Rica, El Salvador. Each marker is an observed value; lines are not drawn across gaps longer than 3 years. Countries without observations for an indicator are simply absent from that panel (Dominican Republic (Non-formal training); Cyprus (Non-formal training); Paraguay (Non-formal training); Costa Rica (Non-formal training); El Salvador (Non-formal training)).

![07_trends_total](figures/07_trends_total.png)

## 07_trends_male

Trends for Cyprus, Czechia, Hungary, Belgium, Slovenia, Albania. Each marker is an observed value; lines are not drawn across gaps longer than 3 years. Countries without observations for an indicator are simply absent from that panel.

![07_trends_male](figures/07_trends_male.png)

## 07_trends_female

Trends for Cyprus, Czechia, Hungary, Belgium, Slovenia, Albania. Each marker is an observed value; lines are not drawn across gaps longer than 3 years. Countries without observations for an indicator are simply absent from that panel.

![07_trends_female](figures/07_trends_female.png)

## 07_coverage_trend_total

Median and middle 50% of reporting countries by year, with the number of reporting countries below. Because the set of reporting countries changes from year to year, movements in the median can reflect which countries report as much as real change.

![07_coverage_trend_total](figures/07_coverage_trend_total.png)

## 07_coverage_trend_male

Median and middle 50% of reporting countries by year, with the number of reporting countries below. Because the set of reporting countries changes from year to year, movements in the median can reflect which countries report as much as real change.

![07_coverage_trend_male](figures/07_coverage_trend_male.png)

## 07_coverage_trend_female

Median and middle 50% of reporting countries by year, with the number of reporting countries below. Because the set of reporting countries changes from year to year, movements in the median can reflect which countries report as much as real change.

![07_coverage_trend_female](figures/07_coverage_trend_female.png)

## 07_gender_trends

Male and Female values for selected countries, using only years where both genders are available. Formal education is not available by gender and is therefore not shown. Some countries show near-zero non-formal values in some years and much higher values in others; this may reflect changes in survey coverage or definitions, so check the source before reading it as a real swing.

![07_gender_trends](figures/07_gender_trends.png)

## 08_scatter_formal_vs_neet

Across 1140 matched country-years from 129 countries, Formal education (Total) is negatively associated with NEET (Total) (Pearson r = -0.70, Spearman ρ = -0.70). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_scatter_formal_vs_neet](figures/08_scatter_formal_vs_neet.png)

## 08_scatter_nonformal_vs_neet_male

Across 332 matched country-years from 83 countries, Non-formal training (Male) is negatively associated with NEET (Male) (Pearson r = -0.22, Spearman ρ = -0.17). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_scatter_nonformal_vs_neet_male](figures/08_scatter_nonformal_vs_neet_male.png)

## 08_scatter_nonformal_vs_neet_female

Across 321 matched country-years from 82 countries, Non-formal training (Female) is negatively associated with NEET (Female) (Pearson r = -0.30, Spearman ρ = -0.24). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_scatter_nonformal_vs_neet_female](figures/08_scatter_nonformal_vs_neet_female.png)

## 08_scatter_nonformal_direct_total_vs_neet

Across 59 matched country-years from 36 countries, Non-formal training (Total) is negatively associated with NEET (Total) (Pearson r = -0.39, Spearman ρ = -0.40). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_scatter_nonformal_direct_total_vs_neet](figures/08_scatter_nonformal_direct_total_vs_neet.png)

## 08_scatter_formal_vs_nonformal

Across 55 matched country-years from 35 countries, Formal education (Total) is positively associated with Non-formal training (Total) (Pearson r = 0.25, Spearman ρ = 0.26). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect.

![08_scatter_formal_vs_nonformal](figures/08_scatter_formal_vs_nonformal.png)

## 08_gender_gap_vs_gender_gap

For 304 country-years with both genders reported for both indicators (78 countries), the gap in non-formal training participation has a Spearman correlation of -0.00 with the NEET gap. Points on the right of the vertical line are country-years where Female training is higher; points above the horizontal line are where Female NEET is higher. This describes an association only.

![08_gender_gap_vs_gender_gap](figures/08_gender_gap_vs_gender_gap.png)

## 08_lag_formal_t_vs_neet_t1

Across 986 matched country-years from 84 countries, Formal education (Total) is negatively associated with NEET (Total) in year t+1 (Pearson r = -0.69, Spearman ρ = -0.69). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions. The lagged comparison is exploratory only.

![08_lag_formal_t_vs_neet_t1](figures/08_lag_formal_t_vs_neet_t1.png)

## 08_lag_nonformal_t_vs_neet_t1

Across 58 matched country-years from 35 countries, Non-formal training (Total) is negatively associated with NEET (Total) in year t+1 (Pearson r = -0.33, Spearman ρ = -0.33). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions. The lagged comparison is exploratory only.

![08_lag_nonformal_t_vs_neet_t1](figures/08_lag_nonformal_t_vs_neet_t1.png)

## 08_sensitivity_nonformal_total_with_derived

Across 295 matched country-years from 76 countries, Non-formal training (Total) is negatively associated with NEET (Total) (Pearson r = -0.29, Spearman ρ = -0.27). Intervals in brackets are 95% bootstrap intervals that resample whole countries, because repeated years from one country are not independent. This is an association, not a causal effect. NEET excludes people in education or training, so part of a negative relationship is built into the definitions.

![08_sensitivity_nonformal_total_with_derived](figures/08_sensitivity_nonformal_total_with_derived.png)

## 09_quadrant_formal_neet

In 2022, 74 countries report both indicators. The dashed lines are the medians of these countries (Formal education 60.1%, NEET 15.5%), not policy targets. 30 countries fall in the higher Formal education / lower NEET quadrant and 30 in the lower Formal education / higher NEET quadrant.

![09_quadrant_formal_neet](figures/09_quadrant_formal_neet.png)

## 09_quadrant_nonformal_neet_male

In 2023, 46 countries report both indicators. The dashed lines are the medians of these countries (Non-formal training 30.6%, NEET 11.0%), not policy targets. 14 countries fall in the higher Non-formal training / lower NEET quadrant and 14 in the lower Non-formal training / higher NEET quadrant.

![09_quadrant_nonformal_neet_male](figures/09_quadrant_nonformal_neet_male.png)

## 09_quadrant_nonformal_neet_female

In 2023, 44 countries report both indicators. The dashed lines are the medians of these countries (Non-formal training 34.5%, NEET 11.0%), not policy targets. 15 countries fall in the higher Non-formal training / lower NEET quadrant and 15 in the lower Non-formal training / higher NEET quadrant.

![09_quadrant_nonformal_neet_female](figures/09_quadrant_nonformal_neet_female.png)

## 10_heatmap_neet_total

40 countries with the most observations for NEET (Total), sorted by average value. Blank (white) cells mean no observation was reported; they are not zero.

![10_heatmap_neet_total](figures/10_heatmap_neet_total.png)

## 10_availability_neet_total

Each row is a country and each column a year. Coverage is uneven: the 60 best-covered countries are shown out of 191 with at least one observation for NEET (Total).

![10_availability_neet_total](figures/10_availability_neet_total.png)

## 10_heatmap_formal_total

40 countries with the most observations for Formal education (Total), sorted by average value. Blank (white) cells mean no observation was reported; they are not zero.

![10_heatmap_formal_total](figures/10_heatmap_formal_total.png)

## 10_availability_formal_total

Each row is a country and each column a year. Coverage is uneven: the 60 best-covered countries are shown out of 132 with at least one observation for Formal education (Total).

![10_availability_formal_total](figures/10_availability_formal_total.png)

## 10_heatmap_nonformal_male

40 countries with the most observations for Non-formal training (Male), sorted by average value. Blank (white) cells mean no observation was reported; they are not zero.

![10_heatmap_nonformal_male](figures/10_heatmap_nonformal_male.png)

## 10_availability_nonformal_male

Each row is a country and each column a year. Coverage is uneven: the 60 best-covered countries are shown out of 85 with at least one observation for Non-formal training (Male).

![10_availability_nonformal_male](figures/10_availability_nonformal_male.png)

## 10_heatmap_nonformal_female

40 countries with the most observations for Non-formal training (Female), sorted by average value. Blank (white) cells mean no observation was reported; they are not zero.

![10_heatmap_nonformal_female](figures/10_heatmap_nonformal_female.png)

## 10_availability_nonformal_female

Each row is a country and each column a year. Coverage is uneven: the 60 best-covered countries are shown out of 84 with at least one observation for Non-formal training (Female).

![10_availability_nonformal_female](figures/10_availability_nonformal_female.png)

## 10_availability_nonformal_total

Each row is a country and each column a year. Coverage is uneven: the 60 best-covered countries are shown out of 78 with at least one observation for Non-formal training (Total).

![10_availability_nonformal_total](figures/10_availability_nonformal_total.png)

## 11_slope_neet_total

101 countries report NEET (Total) in both 2019 and 2022. Among the 20 shown, 6 have a higher value in 2022 (orange) and 14 a lower value (blue). Changes are in percentage points.

![11_slope_neet_total](figures/11_slope_neet_total.png)

## 11_bump_neet_total

Ranks of the 81 countries observed in all of 2014, 2017, 2019, 2022. The 12 countries with the largest rank movement are shown. Ranks are only comparable among this common set of countries, so they can change when a different set of years or countries is used.

![11_bump_neet_total](figures/11_bump_neet_total.png)

## 11_small_multiples_neet_total

NEET (Total) for 12 countries with the most observations, drawn on the same axes so levels can be compared. Lines are not connected across gaps longer than 3 years.

![11_small_multiples_neet_total](figures/11_small_multiples_neet_total.png)

## 11_yoy_neet_total

Canada: 49 consecutive-year changes in NEET (Total), in percentage points (not percent growth). Only pairs of adjacent years are shown. The largest change is +5.9 pp in 2020.

![11_yoy_neet_total](figures/11_yoy_neet_total.png)

## 11_slope_formal_total

56 countries report Formal education (Total) in both 2019 and 2022. Among the 20 shown, 15 have a higher value in 2022 (orange) and 5 a lower value (blue). Changes are in percentage points.

![11_slope_formal_total](figures/11_slope_formal_total.png)

## 11_bump_formal_total

Ranks of the 42 countries observed in all of 2014, 2016, 2018, 2022. The 12 countries with the largest rank movement are shown. Ranks are only comparable among this common set of countries, so they can change when a different set of years or countries is used.

![11_bump_formal_total](figures/11_bump_formal_total.png)

## 11_small_multiples_formal_total

Formal education (Total) for 12 countries with the most observations, drawn on the same axes so levels can be compared. Lines are not connected across gaps longer than 3 years.

![11_small_multiples_formal_total](figures/11_small_multiples_formal_total.png)

## 11_yoy_formal_total

Cyprus: 25 consecutive-year changes in Formal education (Total), in percentage points (not percent growth). Only pairs of adjacent years are shown. The largest change is -12.6 pp in 2004.

![11_yoy_formal_total](figures/11_yoy_formal_total.png)

## 11_slope_nonformal_female

17 countries report Non-formal training (Female) in both 2021 and 2024. Among the 17 shown, 12 have a higher value in 2024 (orange) and 5 a lower value (blue). Changes are in percentage points.

![11_slope_nonformal_female](figures/11_slope_nonformal_female.png)

## 11_bump_nonformal_female

Ranks of the 9 countries observed in all of 2015, 2018, 2021, 2023. The 9 countries with the largest rank movement are shown. Ranks are only comparable among this common set of countries, so they can change when a different set of years or countries is used.

![11_bump_nonformal_female](figures/11_bump_nonformal_female.png)

## 11_small_multiples_nonformal_female

Non-formal training (Female) for 12 countries with the most observations, drawn on the same axes so levels can be compared. Lines are not connected across gaps longer than 3 years.

![11_small_multiples_nonformal_female](figures/11_small_multiples_nonformal_female.png)

## 11_yoy_nonformal_female

Czechia: 20 consecutive-year changes in Non-formal training (Female), in percentage points (not percent growth). Only pairs of adjacent years are shown. The largest change is +34.4 pp in 2023.

![11_yoy_nonformal_female](figures/11_yoy_nonformal_female.png)
