# Data

## About the dataset

**Afrobarometer** is an independent, non-partisan research network that measures what Africans think about democracy, governance, the economy and society. Every few years it runs a survey in many African countries with the same questionnaire. We use **Round 10** (2024-2025), the most recent one, in its merged version with the 38 countries together.

**How the data was collected**
- **Face-to-face interviews** at the respondent's home, in the language the respondent chooses (112 languages in this round).
- **Nationally representative samples** of adult citizens (18 years or older): usually 1,200 people per country, and 1,600 or 2,400 in some larger countries. With 1,200 people the margin of error of a percentage is about ±3 points (95% confidence).
- **Random sample in several stages:** the country is divided by region and urban/rural area; areas are drawn at random (larger areas have more chance), then households in each area, then one adult in each household. Interviewers alternate between men and women, so the sample is half men, half women.
- Because some groups end up over- or under-represented, the data includes **weights** that correct the sample so that it matches the adult population of each country (and, for the multi-country weight, the relative population of the countries).

**What one row and one column are**

One row is one person interviewed. The 425 columns are:

| Group | Columns | Examples |
|---|---|---|
| Survey questions (Q1-Q101) | 281 | age, living conditions, trust, corruption, democracy, health, climate change, migration (Q71-Q73), employment, education |
| Interview context and interviewer | 39 | language of interview, others present, interviewer's age, gender and comments |
| Visit records | 40 | why a household could not be interviewed |
| Observations of the sampled area (`EA_*`) | 21 | electricity grid, piped water, school, clinic, road condition, police in the area |
| Derived variables | 23 | lived poverty index, education and religion groups, age groups, demand for democracy |
| Identification, location and time | 17 | respondent id, country, African region, urban/rural, province, date and length of the interview |
| Weights | 4 | within-country and multi-country weights |

Answers are stored as **numeric codes** (for example 0 = *not at all* ... 3 = *a lot*), and the meaning of each code is in the value labels of the SPSS file and in the codebook. Special answers (*don't know*, *refused*, *not applicable*, *not asked in this country*, *missing*) also have codes, which change from one question to another.

**What we use from it:** the target (Q71A, considered emigrating), destination and reason (Q71B, Q72), 51 questions turned into 26 features, the country and African region, and the weights. The reasons for each choice are in `notebooks/01_data_and_model.ipynb` (sections 1.6 and 2).

**Citation:** Afrobarometer Data, 38 countries, Round 10, 2024-2025, available at https://www.afrobarometer.org.

## Raw data

| File | Content |
|---|---|
| `raw/AB_R10_merged_38ctry.sav.zip` | Afrobarometer Round 10 merged dataset (SPSS file, zipped): 50,961 respondents, 38 countries, 425 variables, interviews from January 2024 to September 2025. Source: https://www.afrobarometer.org/data/merged-data/ ([codebook](https://www.afrobarometer.org/wp-content/uploads/2026/10/Merge_Round_10_Codebook_09.09.26.pdf)) |

The notebook `01_data_and_model.ipynb` unzips it into `raw/AB_R10_merged_38ctry.sav` (68 MB, not stored in git).

## Processed data

All the files in `processed/` are created by `notebooks/01_data_and_model.ipynb` (section 5 and 7). Running the notebook again creates exactly the same files.

| File | One row is... | Used for |
|---|---|---|
| [`emigration_individual.csv`](#emigration_individualcsv) | a person (50,646 rows) | SHAP, Streamlit app, any new analysis |
| [`model_test_set.csv`](#model_test_setcsv) | a person of the test set (7,597 rows) | SHAP (same data the model was evaluated on) |
| [`tableau_country.csv`](#tableau_countrycsv) | a country (38 rows) | Tableau: map, rankings |
| [`tableau_profiles.csv`](#tableau_profilescsv) | a country x profile group | Tableau: who considers emigrating in each country |
| [`tableau_destinations_reasons.csv`](#tableau_destinations_reasonscsv) | a country x destination or reason | Tableau: where and why |

**Percentages and weights.** All the percentages in the `tableau_*` files are **weighted** with the within-country weight, so they represent the adult population of each country. To combine several countries (for example a region), use `weight_all` from `emigration_individual.csv`; do not average the country percentages.

---

### `emigration_individual.csv`

One row per person with a valid answer to Q71A (315 people without a valid answer are removed). Missing values are empty cells (they are **not** filled in this file).

**Identification and weights**

| Column | Description |
|---|---|
| `respondent` | Afrobarometer respondent id (`RESPNO`) |
| `country` | country name |
| `iso3` | ISO 3166 alpha-3 country code (e.g. `GHA`), recognised by Tableau maps |
| `african_region` | West, Central, East, North or Southern Africa (`COUNTRY.BY.REGION`) |
| `weight_country` | within-country weight (`withinwt_hh`): use it for percentages inside one country |
| `weight_all` | multi-country weight (`Combinwt_new_hh`): use it for percentages over several countries |

**Target, destination and reason**

| Column | Description |
|---|---|
| `emigration_level` | answer to Q71A: Not at all, A little bit, Somewhat, A lot |
| `considered` | **target**: 1 = considered emigrating (a little, somewhat or a lot), 0 = not at all |
| `destination` | most likely destination (Q71B), only for `considered` = 1. **Never use it as a model feature** (leakage) |
| `reason` | main reason to emigrate (Q72), only for `considered` = 1. **Never use it as a model feature** (leakage) |

**Model features (26)**

| Column | Source question | Values |
|---|---|---|
| `age` | Q1 | years (18-102) |
| `female` | Q101 | 1 woman, 0 man |
| `education` | Q96 | 0 no formal schooling, 1 informal, 2 some primary, 3 primary, 4 some secondary, 5 secondary, 6 post-secondary (not university), 7 some university, 8 university, 9 post-graduate |
| `urban` | URBRUR | 1 urban, 0 rural or peri-urban |
| `looking_for_work` | Q94A | 1 not working and looking for work |
| `works_part_time` | Q94A | 1 works part time |
| `works_full_time` | Q94A | 1 works full time (all three 0 = not working and not looking) |
| `student` | Q94B | 1 student |
| `farmer` | Q94B | 1 agriculture, farming, fishing or forestry |
| `homemaker` | Q94B | 1 housewife / homemaker |
| `digital_use` | index of Q90J, Q65D, Q65E | how often the person uses the internet and gets news from social media and the internet: 0 never ... 4 every day |
| `computer` | Q90D | 0 no one in the household has one, 1 someone else in the household, 2 personally owns |
| `bank_account` | Q90E | same scale as `computer` |
| `mobile_money` | Q90G | same scale as `computer` |
| `lived_poverty` | index of Q7A-Q7E | how often the household went without food, water, medical care, cooking fuel or cash income in the past year: 0 never ... 4 always |
| `living_conditions` | Q4B | own living conditions: 1 very bad ... 5 very good |
| `living_vs_last_year` | Q5B | own living conditions compared with 12 months ago: 1 much worse ... 5 much better |
| `country_economy` | Q4A | country's economic condition: 1 very bad ... 5 very good |
| `country_right_direction` | Q3 | 1 the country is going in the right direction, 0 wrong direction |
| `trust_institutions` | index of Q37A, B, C, G, H, I, J | trust in the president, parliament, electoral commission, police, army, courts and health ministry: 0 not at all ... 3 a lot |
| `corruption` | index of Q38A, B, C, E, F, G | how many people in the presidency, parliament, civil service, police, courts and tax office are corrupt: 0 none ... 3 all of them |
| `government_performance` | index of Q47A-J | how well the government handles the economy, living standards, jobs, prices, inequality, crime, health, education, water and corruption: 1 very badly ... 4 very well |
| `feels_unsafe` | Q9 | how often felt unsafe walking in the neighbourhood: 0 never ... 4 always |
| `free_speech` | Q10A | freedom to say what you think: 1 not at all free ... 4 completely free |
| `democracy_satisfaction` | Q33 | 0 the country is not a democracy, 1 not at all satisfied ... 4 very satisfied |
| `social_trust` | index of Q87A-D | trust in relatives, neighbours, other citizens and people of other religions: 0 not at all ... 3 a lot |

An **index** is the average of its questions, computed when the person answered at least half of them (Cronbach's alpha 0.78-0.90, see notebook section 3.1). Special codes (don't know, refused, not asked...) were turned into missing values before.

**Groups for charts** (readable versions of the features)

| Column | Values |
|---|---|
| `age_group` | 18-24, 25-34, 35-44, 45-54, 55-64, 65+ |
| `education_level` | No formal (0-1), Primary (2-3), Secondary (4-5), Post-secondary (6-9) |
| `gender` | Man, Woman |
| `area` | Urban, Rural / peri-urban |
| `employment` | Not working, not looking; Looking for work; Part time; Full time |
| `occupation` | 14 occupations (Student, Farming / fishing, Trader / vendor, Mid-level professional...) |

---

### `model_test_set.csv`

The 15% test set used to evaluate the final model (`random_state=42`).

| Columns | Description |
|---|---|
| 26 features | as in `emigration_individual.csv`, but **missing values already filled** with the train median |
| `country_Angola` ... `country_Zimbabwe` | 38 country columns (1 = the person lives in that country) |
| `considered` | target |
| `country` | country name (to group the results by country) |

Columns to give to the model: `model_info['features'] + model_info['country_columns']` (see [`models/README.md`](../models/README.md)).

---

### `tableau_country.csv`

| Column | Description |
|---|---|
| `country`, `iso3`, `african_region` | country, ISO3 code and African region |
| `respondents` | number of people in the data |
| `pct_considered` | % of adults who considered emigrating (weighted) |
| `pct_a_little_bit`, `pct_somewhat`, `pct_a_lot` | % of adults for each level of Q71A (they add up to `pct_considered`) |
| `mean_age`, `mean_education`, `mean_digital_use`, `mean_lived_poverty`, `mean_trust_institutions`, `mean_corruption`, `mean_government_performance`, `mean_feels_unsafe` | weighted country averages of these features (same scales as above) |

### `tableau_profiles.csv`

| Column | Description |
|---|---|
| `country`, `iso3` | country |
| `dimension` | `age_group`, `education_level`, `gender`, `area` or `employment` |
| `group` | group inside the dimension (e.g. `18-24`, `Woman`, `Urban`) |
| `pct_considered` | % of the group who considered emigrating (weighted) |
| `respondents` | number of people in the group: be careful with small groups (< 50) |

### `tableau_destinations_reasons.csv`

| Column | Description |
|---|---|
| `country`, `iso3` | country |
| `question` | `destination` (Q71B) or `reason` (Q72) |
| `answer` | destination (Europe, North America, Main country in own region...) or reason (Find work, Economic hardship...) |
| `pct` | % among the people of the country who considered emigrating (weighted); the answers of one question add up to 100 in each country |
