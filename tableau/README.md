# Tableau story

**What drives emigration intentions in Africa?** (Afrobarometer Round 10)
Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534) · Visual Analytics, UPF

[`afrobarometer_emigration_story.twbx`](afrobarometer_emigration_story.twbx) is a packaged workbook: it carries its own data, so it opens on any computer with **Tableau Public** (or Tableau Desktop) without the CSV files. The last tab is the story.

| | |
|---|---|
| **Story** | 6 story points, one or two for each business question |
| **Dashboards** | 6 (D1 to D6) |
| **Sheets** | 14 |
| **Data sources** | 9 CSV files of [`data/processed/`](../data/processed), stored as extracts |

Every percentage is **weighted** with the survey weights. Results for several countries together (all countries, a region, an education level...) are computed from the individual answers with `weight_all`, never by averaging country percentages. This is why the "All countries" reference lines are a fixed value (45.6%) rather than Tableau's average line.

## The story

| # | Story point | Dashboard | Business question |
|---|---|---|---|
| 1 | 45.6% have considered emigrating: from 79% in Guinea-Bissau to 9% in Tanzania | D1 Where | 1 |
| 2 | The young, educated and connected, students and job seekers consider it most | D2 Who | 2 |
| 3 | Less trust in institutions and more corruption: more intention | D3 Countries | 3 |
| 4 | In the model the person weighs most (digital use, age), then the country | D4 Model | 3 |
| 5 | Hardship paradox: poverty raises the intention at equal resources | D5 Paradox | 3 |
| 6 | 78% would leave Africa, mostly for Europe and North America; 84% for economic reasons | D6 Where to and why | 4 |

## Dashboards

**D1 Where.** Where do people want to emigrate most?
- *1a Map*: % who have considered emigrating in each of the 38 countries. The tooltip also gives the % who considered it "a lot".
- *1b Ranking*: the countries sorted by that %, coloured by African region, with a line for all countries (45.6%).
- *1d Regions*: the same % for each African region. West Africa is the highest (56%) and East Africa the lowest (33%).
- Interaction: hovering a country on the map highlights it in the ranking; clicking a region filters the map and the ranking.

**D2 Who.** Who considers emigrating?
- *2 Profile*: the % for each group of people (by age group, education, employment, gender or area) in the chosen country, next to all countries together. Groups with fewer than 50 respondents are hidden.
- Controls: *Country* and *Profile*.
- The pattern is the same almost everywhere: 58% of 18-24 year olds against 19% of people over 65, and 57% with post-secondary education against 33% with no formal schooling.

**D3 Countries.** What do countries with more intention have in common?
- *3a Country variable*: one dot per country, with the % on the y axis and a country average chosen with the *Country variable* control on the x axis. Options: trust in institutions, perceived corruption, digital use, lived poverty, government performance or mean age. A trend line and the correlation are included, for example r = -0.39 for trust and r = +0.43 for corruption.
- *3b Country effect*: the model's effect of living in each country, for people with the same profile, against the real %. It follows the real rate (r = 0.95), from Tanzania (lowest) to Liberia (highest).
- Interaction: hovering a country highlights it in both charts.

**D4 Model.** What weighs most in the model?
- *4a SHAP importance*: share of the total mean |SHAP| of every feature of the LightGBM model (test ROC-AUC 0.789), coloured by family.
- *4b Families*: the same shares by family: personal profile 54.6%, country 20.5%, views on the country and institutions 18.9%, economic hardship 6.0%.

**D5 Paradox.** Does poverty push people to leave?
- *5a In the data*: % who have considered emigrating by how often the person went without basic needs, with one line per education level and one for all people. All people stays flat (43% to 46%), while every education line goes up.
- *5b Inside the model*: SHAP value of lived poverty by the same levels. It rises from about -0.15 to +0.19 log-odds, by the same amount at every education level.

**D6 Where to and why.** Where would they go, and why?
- *6a Destination map*: % of people in each country who would go to the destination chosen with the *Destination* control.
- *6b Who goes where* and *6c Why*: destinations (Africa, Europe, North America, other outside Africa) and reasons (find work, hardship, study, other) for each group, with the grouping chosen with *Group people by* (African region, education, age group, gender or area).
- *6d Overall*: the same for all countries together: Europe 33%, North America 28%, Africa 22.5%; find work 50%, hardship 29%.


## Data sources

| Data source | File | Used in |
|---|---|---|
| Country | `tableau_country.csv` | D1, D3 |
| Regions | `tableau_regions.csv` | D1 |
| Profiles | `tableau_profiles_all.csv` | D2 |
| Individual | `emigration_individual.csv` | D5 |
| SHAP importance | `shap_importance.csv` | D4 |
| SHAP country | `shap_country_effect.csv` | D3 |
| SHAP test | `shap_values_test.csv` | D5 |
| Destinations by country | `tableau_destinations_reasons.csv` | D6 |
| Where and why by group | `tableau_where_why_groups.csv` | D6 |

Most files are created by [notebook 01](../notebooks/01_data_and_model.ipynb) and [notebook 02](../notebooks/02_explainability_shap.ipynb). Three of them (`tableau_regions.csv`, `tableau_profiles_all.csv` and `tableau_where_why_groups.csv`) hold results for several countries together and are created by [`prepare_tableau_data.py`](prepare_tableau_data.py). The meaning of every column is in [`data/README.md`](../data/README.md).
