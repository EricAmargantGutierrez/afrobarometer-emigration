# Next steps: SHAP, Tableau, Streamlit app and report

Guide to continue the project from the clean data and the trained model. It is only for the development phase and will be deleted before the final delivery (see the last section).

Notebook 01 is complete and runs end to end, locally and in Colab. Everything below builds on its outputs.

---

## 1. What is ready

| For | Use | Details |
|---|---|---|
| SHAP | `models/lightgbm_model.pkl`, `models/model_info.json`, `data/processed/model_test_set.csv` | [`models/README.md`](models/README.md): tested code to load the model and the test set |
| Tableau | `data/processed/tableau_country.csv`, `tableau_profiles.csv`, `tableau_destinations_reasons.csv` (and `emigration_individual.csv` for anything else) | [`data/README.md`](data/README.md): every column explained |
| Streamlit app | `data/processed/emigration_individual.csv`, the `tableau_*.csv` files, `models/` | [`models/README.md`](models/README.md): tested code to predict a new person |

The charts and numbers of notebook 01 (section 4 for the EDA, section 6 for the model) can be reused directly in Tableau, the app, the report and the slides.

## 2. What we found (build on it)

Your results should confirm, deepen or nuance these findings, not start from zero.

1. **Big differences between countries:** 45.6% of adults have considered emigrating (weighted), from 79% in Guinea-Bissau to 9% in Tanzania. West Africa 56%, East Africa 33%. The intensity also changes: in The Gambia and Lesotho about 80% of those who considered it say *a lot*, in Mauritius only 32%.
2. **Within a country, the personal profile weighs most:** young (58% of 18-24 vs 19% of 65+), educated, digitally connected, students and people looking for work. Women and rural people somewhat less.
3. **The hardship paradox:** poverty alone looks unrelated to intention, but inside each education level the poorest consider emigrating more. The poorest have fewer resources (education, connection) to consider leaving: aspirations need capabilities.
4. **Between countries, institutions matter:** countries with lower trust in institutions (r = -0.39) and more perceived corruption (r = 0.43) have more intention.
5. **Country and person both matter:** model AUC 0.678 with the country only, 0.741 with personal features only, **0.789** with both (final LightGBM, test set).
6. **Where and why:** 78% would go outside Africa (Europe 33%, North America 28%), except Southern Africa, where South Africa is the first destination (35%). 84% give economic reasons, mainly finding work (50%). **Who goes where:** the more educated aim further and for opportunities (post-secondary: 36% North America, 11% Africa); the less educated more often stay in Africa and leave to escape hardship (no formal education: hardship 44% of the reasons). Same aspirations-capabilities story as the paradox (notebook section 4.4).

## 3. Things to be careful with

- **Weights.** Every percentage must be weighted, otherwise countries with bigger samples (Ghana, Kenya, Tanzania, Uganda: 2,400 people) count double. The `tableau_*` files are already weighted. With `emigration_individual.csv` in Tableau, create a calculated field: `SUM([Considered] * [Weight Country]) / SUM([Weight Country])` inside one country, or with `[Weight All]` when several countries are combined.
- **Never average the country percentages** to get a region or Africa: use `emigration_individual.csv` with `weight_all`.
- **Small groups** in `tableau_profiles.csv`: check `respondents` and hide groups with fewer than about 50 people.
- **Destination and reason** (`destination`, `reason`) only exist for people who considered emigrating, and they are not model features (they would reveal the answer).
- **Country columns in SHAP:** the model has 38 country columns. Shown one by one they look small; summed they are the biggest single factor (see the code below).
- **Correlated features share the credit:** digital use, education, computer and bank account go together, so SHAP splits their effect between them. Read them as one "resources and connection" group.
- **Wording:** we measure the *intention* to emigrate, not actual migration, and SHAP shows *associations*, not causes. Talk about aspirations and drivers, not about migration as a threat.

## 4. SHAP (notebook 02)

We already checked that SHAP works on the final model and that its results agree with the EDA. To combine the 38 country columns into one value:

```python
import json, pickle
import numpy as np, pandas as pd, shap

with open('models/lightgbm_model.pkl', 'rb') as f:
    model = pickle.load(f)
with open('models/model_info.json') as f:
    info = json.load(f)
test = pd.read_csv('data/processed/model_test_set.csv')
F, C = info['features'], info['country_columns']
X_test = test[F + C]

explainer = shap.Explainer(model)
sv = explainer(X_test)                                   # values in log-odds, shape (7597, 64)

country_shap = sv.values[:, len(F):].sum(axis=1)          # 38 country columns -> one "country" value
sv_grouped = shap.Explanation(values=np.column_stack([sv.values[:, :len(F)], country_shap]),
                              base_values=sv.base_values,
                              data=np.column_stack([X_test[F].values, np.zeros(len(X_test))]),
                              feature_names=F + ['country'])
shap.plots.beeswarm(sv_grouped)
```

What we expect to see (from our checks), and the plots that show it best:

| Plot | What it should show |
|---|---|
| **Bar** (mean \|SHAP\|, grouped) | country first (about 20%), then digital use (13%) and age (12%), then looking for work, gender, feeling unsafe, trust, lived poverty, education |
| **Beeswarm** (grouped) | younger, more connected, more educated, more insecure and lower-trust people push the prediction up; women and older people down |
| **Scatter / dependence: `lived_poverty` coloured by `education`** | **the hardship paradox seen by the model**: more poverty raises the prediction at every education level (from about -0.15 to +0.15). This links SHAP to the EDA, the strongest story of the project |
| Scatter: `age`, `digital_use`, `trust_institutions` | the shape of each effect (for example whether age matters mostly before 35) |
| **Waterfall / force** for 2-3 real people | e.g. a young, educated, urban person in a high-intention country vs an older farmer in a low-intention country: why the model gives them such different probabilities |
| **Country effect**: mean SHAP of the country value per country | it follows the real rate of each country (r = 0.93): the "context" part of the story |
| Decision plot | how several people with similar profiles end up in different places because of their country |

This answers business question 3 with the model: personal profile vs economic hardship vs views on institutions vs country.

## 5. Tableau story

One story point per business question, with the files already prepared:

| Story point | Data | Suggested view |
|---|---|---|
| 1. Where intention is highest | `tableau_country.csv` | **map** (give `iso3` the geographic role *Country/Region*), ranking coloured by `african_region`, stacked bars of `pct_a_little_bit` / `pct_somewhat` / `pct_a_lot` |
| 2. Who considers emigrating | `tableau_profiles.csv` | bars by age group, education, employment, gender and area, with a **country filter** |
| 3. What drives it | `tableau_country.csv` + SHAP results | scatter of `mean_trust_institutions` or `mean_corruption` vs `pct_considered` (one point per country); the SHAP bar and the hardship paradox chart |
| 4. Where and why | `tableau_destinations_reasons.csv` | destinations and reasons by country (filter `question`); destination by African region (join with `tableau_country.csv` on `iso3` for the region); destination and reason by education level from `emigration_individual.csv` (weighted with `weight_all`) |

## 6. Streamlit app

A multipage app as in the course (sidebar, widgets, `st.cache_data`, `session_state`, plotly charts). A possible structure:

1. **Home:** the question, the key numbers and a plotly map (`px.choropleth(..., locations='iso3')`).
2. **Explore countries:** select a country and see its rate, intensity, profiles, destinations and reasons (`tableau_*` files).
3. **Predict:** the user enters a profile and gets the probability of having considered emigrating. Ask only for the most important inputs (country, age, gender, education, area, employment, digital use, lived poverty, trust in institutions): the other features get the median automatically, as in the code in [`models/README.md`](models/README.md). The scales of each input are in [`data/README.md`](data/README.md). Optionally show the SHAP waterfall of that person.
4. **About the model:** AUC, the country vs person comparison and the limitations.

## 7. Report sections still to write

XAI findings (SHAP), Tableau insights and conclusions. The *Future improvements* list in the README can close the conclusions. The problem, dataset and EDA, methodology and model results sections come from notebook 01.

## 8. Before the final delivery

**Delete these files:**

| File | Why |
|---|---|
| `PROJECT_NOTES.md` | working notes, only for the development phase |
| `NEXT_STEPS.md` | this guide |

**Update** in `README.md`: the *Project status* checklist (all done) and the title *Main findings so far* (add the SHAP and Tableau findings).

**The runnable .zip:** download it from GitHub (*Code > Download ZIP*). It automatically leaves out the files git ignores, such as the unzipped `data/raw/AB_R10_merged_38ctry.sav` (68 MB), `__pycache__` and `.ipynb_checkpoints`. The data zip, the processed data and the models are included, so everything runs.
