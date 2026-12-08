# What drives emigration intentions in Africa?

**Predicting and explaining who considers emigrating, with Afrobarometer Round 10 (38 countries, 2024-2025).**

| | |
|---|---|
| **Authors** | Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534) |
| **Course** | Visual Analytics, Universitat Pompeu Fabra (UPF) |
| **Notebooks** | [01 - Data preparation, EDA and model](notebooks/01_data_and_model.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/EricAmargantGutierrez/afrobarometer-emigration/blob/main/notebooks/01_data_and_model.ipynb) <br> [02 - Explainability with SHAP](notebooks/02_explainability_shap.ipynb) [![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/EricAmargantGutierrez/afrobarometer-emigration/blob/main/notebooks/02_explainability_shap.ipynb) |

## Overview

**45.6% of adults in the 38 surveyed countries have considered emigrating**, but the share goes from 79% in Guinea-Bissau to 9% in Tanzania. We want to understand which living conditions and opinions are linked to these aspirations. To do it we:

1. clean and explore the Afrobarometer Round 10 survey,
2. train a machine learning model that predicts whether a person has considered emigrating,
3. explain the model with SHAP,
4. communicate the results with a Tableau story and a Streamlit app.

## Business questions

1. Which countries and African regions (West, Central, East, North, Southern) have the highest emigration intention?
2. What profile do people who consider emigrating have (age, education, employment, urban/rural)?
3. Which factors weigh most: personal profile (age, education, connectivity), economic hardship, or views on institutions and corruption?
4. Where do people want to go, and why?

## Main findings

- **Countries:** West Africa has the highest intention (56%) and East Africa the lowest (33%), but countries differ a lot inside each region.
- **Profile:** young (58% of 18-24 year olds), educated (57% with post-secondary education), students (68%), people looking for work, urban residents and men.
- **Factors:** within a country, the personal profile weighs most (digital use, age, education), followed by low trust in institutions, perceived corruption and insecurity. **Hardship paradox:** poverty only increases intention when we compare people with the same education, because the poorest have fewer resources to consider leaving. Between countries, low trust and high corruption go with more intention.
- **Where and why:** 78% would go outside Africa (Europe 33%, North America 28%), except in Southern Africa, where South Africa is the first destination. 84% give economic reasons, mainly finding work. The more educated aim further (North America) and for opportunities; the less educated more often for a nearby African country and to escape hardship.
- **Model:** LightGBM with personal features and country, **test ROC-AUC 0.789** (logistic regression 0.778). Personal features alone reach 0.741 and the country alone 0.678.
- **Explainability (SHAP):** the personal profile makes up 55% of the total |SHAP|, the country 20% (the biggest single factor), views on the country and institutions 19% and economic hardship 6%. Digital use and age are the strongest personal features. Inside the model **more poverty always raises the intention, by the same amount at every education level**: the hardship paradox of the EDA, now separated from the effect of resources. The country effect follows the real country rate (r = 0.95): the same person goes from 0.92 in Liberia to 0.45 in Tanzania.

## Approach

```mermaid
flowchart LR
    A[Afrobarometer R10<br>50,961 respondents] --> B[Cleaning and<br>feature engineering]
    B --> C[EDA]
    B --> D[ML model<br>LogReg vs RF vs LightGBM]
    D --> E[SHAP<br>explainability]
    C --> F[Tableau story]
    E --> F
    D --> G[Streamlit app]
    E --> G
```

- **Target:** 1 if the person considered emigrating a little, somewhat or a lot (`Q71A` = 1, 2, 3), 0 if not at all. 315 people without a valid answer are dropped.
- **Features (26):** demographics, work, connectivity, economic hardship, views on the country, and indexes of trust in institutions, corruption, government performance and social trust (averages of related questions, Cronbach's alpha 0.78-0.90), plus the country.
- **Not used as features:** destination (`Q71B`) and reason (`Q72`), only asked to people who considered emigrating (leakage); questions not asked in every country; questions about migration itself or attitudes towards immigrants; interviewer variables.
- **Weights:** used for all percentages (EDA and Tableau), not for training the model.

The reasons behind every decision (which questions we keep, how we clean them, why each index, how we choose the model and the cutoff) are explained step by step in [notebook 01](notebooks/01_data_and_model.ipynb), next to the code and the charts that support them.

## How the steps connect

Each step saves its results in files that the next steps read, so every part can be run on its own.

| Step | Where | Reads | Produces |
|---|---|---|---|
| 1. Cleaning, features, EDA, model | `notebooks/01_data_and_model.ipynb` | `data/raw/AB_R10_merged_38ctry.sav.zip` | the 5 files in `data/processed/` and the 3 files in `models/` |
| 2. Explainability (SHAP) | `notebooks/02_explainability_shap.ipynb` | `models/lightgbm_model.pkl`, `models/model_info.json`, `data/processed/model_test_set.csv`, `tableau_country.csv` | SHAP charts and findings, the 3 `shap_*.csv` files in `data/processed/` |
| 3. Tableau story | `tableau/afrobarometer_emigration_story.twbx` (open with Tableau Public; [contents](tableau/README.md)) | `data/processed/tableau_*.csv`, `shap_*.csv` (`tableau/prepare_tableau_data.py` adds 3 files for groups of countries and people) | Tableau story: 6 story points, 6 dashboards, 14 sheets |
| 4. Streamlit app | `app/` | `data/processed/emigration_individual.csv`, `models/` | interactive app |
| 5. Report | `report/` | results of all the steps | final PDF |

- What every column of the data files means: [`data/README.md`](data/README.md)
- How to load the model and prepare new data for it: [`models/README.md`](models/README.md)

## Data

| | |
|---|---|
| **Source** | [Afrobarometer Round 10 merged data](https://www.afrobarometer.org/data/merged-data/), 38 countries ([codebook](https://www.afrobarometer.org/wp-content/uploads/2026/10/Merge_Round_10_Codebook_09.09.26.pdf)) |
| **What it is** | Face-to-face survey of nationally representative random samples of adults (18+) in each country, with the same questionnaire everywhere: economy, living conditions, democracy, trust, corruption, services, migration... |
| **Size** | 50,961 respondents (one row per person), 425 variables, interviews from January 2024 to September 2025 |
| **Details** | How the sample was drawn, what the 425 columns contain and every column of our clean files: [`data/README.md`](data/README.md) |
| **File** | `data/raw/AB_R10_merged_38ctry.sav.zip` (SPSS file, zipped). The notebook unzips it automatically. |

## Repository structure

```
afrobarometer-emigration/
├── data/
│   ├── README.md                         data dictionary: every file and column explained
│   ├── raw/                              Afrobarometer Round 10 data (zipped .sav)
│   └── processed/
│       ├── emigration_individual.csv     one row per person: target, features, groups, weights
│       ├── model_test_set.csv            test set used to evaluate the model (for SHAP)
│       ├── tableau_country.csv           one row per country (weighted)
│       ├── tableau_profiles.csv          % considered by country and profile group (weighted)
│       ├── tableau_destinations_reasons.csv
│       ├── tableau_regions.csv           one row per African region (weighted, for Tableau)
│       ├── tableau_profiles_all.csv      profiles of each country and of all countries together
│       ├── tableau_where_why_groups.csv  destination and reason by region, education, age...
│       ├── shap_importance.csv           mean |SHAP| of every feature (and the country)
│       ├── shap_country_effect.csv       mean SHAP value of each country
│       └── shap_values_test.csv          SHAP values of every person of the test set
├── notebooks/
│   ├── 01_data_and_model.ipynb           loading, cleaning, features, EDA, export, ML model
│   └── 02_explainability_shap.ipynb      SHAP explanations of the model
├── models/
│   ├── README.md                         how to load the model and use it (SHAP, app)
│   ├── lightgbm_model.pkl                final model
│   ├── logistic_regression.pkl           baseline model and its scaler
│   └── model_info.json                   features, country columns, medians, cutoff, versions
├── app/                                  Streamlit app
│   ├── Home.py                           home page (run this file)
│   ├── utils.py                          shared code: cached data, model, prediction with SHAP
│   └── pages/                            Explore countries, Predict, About the model
├── tableau/
│   ├── afrobarometer_emigration_story.twbx  the Tableau story (open with Tableau Public)
│   ├── README.md                         what the story contains: story points, dashboards, data sources
│   └── prepare_tableau_data.py           creates the 3 extra Tableau files
├── report/
│   ├── report.pdf                        the 3-page report (written in Google Docs, exported to PDF)
│   ├── make_figures.py                   creates figures/ from data/processed
│   └── figures/                          the 2 figures of the report (SVG)
├── presentation/
│   ├── make_slide_figures.py             creates the chart images of the slides
│   └── figures/                          the 4 charts used in the slides (PNG)
└── requirements.txt
```

## How to run

**On your computer**

```bash
pip install -r requirements.txt
jupyter notebook notebooks/
```

Run the notebooks in order (`01`, then `02`). They read the data from `data/raw/` and save their outputs in `data/processed/` and `models/`.

**In Google Colab**

1. Download the data file: [AB_R10_merged_38ctry.sav.zip](https://github.com/EricAmargantGutierrez/afrobarometer-emigration/raw/main/data/raw/AB_R10_merged_38ctry.sav.zip) (12 MB).
2. Open a notebook with its *Open in Colab* button and click *Runtime > Run all*.
3. When the *Choose files* button appears (section 1.1), upload the zip. The notebook installs what it needs, unzips the file and reads it.

**Streamlit app**

From the project folder (after `pip install -r requirements.txt`):

```bash
streamlit run app/Home.py
```

It opens in the browser at http://localhost:8501 and has four pages:

| Page | What it shows |
|---|---|
| **Home** | key numbers, map of Africa with the % who considered emigrating, rate by region, main findings |
| **Explore countries** | for one country: rate, intensity, profile (age, education, employment, gender, area) compared with all countries, destinations and reasons, country effect in the model. *Compare countries*: ranking and scatter of country averages (trust, corruption...) vs intention |
| **Predict** | describe a person (country, age, gender, education, employment, internet use, poverty, trust...) and get the probability that they considered emigrating, the SHAP explanation (waterfall), the same person in every country, and a table to compare saved profiles |
| **About the model** | test metrics with an interactive cutoff (ROC curve, confusion matrix), model comparison, SHAP importance, dependence plots, the hardship paradox, the country effect and the limitations |

The app reads the files of `data/processed/` and `models/` (created by the notebooks), so the notebooks do not need to be run first.

## Project status

- [x] Proposal approved
- [x] Data loading, cleaning and feature engineering
- [x] Exploratory data analysis (4 business questions)
- [x] Clean datasets for the model, SHAP, the app and Tableau
- [x] Machine learning model (logistic regression, Random Forest, LightGBM)
- [x] Explainability with SHAP
- [x] Tableau story
- [x] Streamlit app
- [x] Report (`report/report.pdf`)
- [x] Presentation (15 slides, Google Slides)

## Future improvements

- **Then vs now:** compare with Afrobarometer Round 7 (2016-2018) to see how emigration intention has changed in the countries surveyed in both rounds.
- **Country context:** add country-level data (GDP, unemployment, size of the diaspora, remittances, distance to Europe) to explain why some countries have much higher intention than others.
- **Intensity of the intention:** model the four answers (not at all, a little, somewhat, a lot) instead of a yes/no target.
- **Who chooses each destination:** we describe where people want to go and why (business question 4), but our model only predicts *whether* someone has considered emigrating. A second model could explain *which* destination each person chooses from their profile (for example, whether young graduates aim more for North America and other groups for a neighbouring African country).
- **Interviewer effect:** use models that separate the effect of the interviewer and of the area from the effect of the person (for example multilevel models).
- **From intention to action:** link intentions with data on actual migration, since considering emigrating does not mean leaving.

## How to read the results

- The target measures the **intention** to emigrate (having considered it), not actual migration.
- The model and SHAP show **associations**, not causes.
- We look at emigration as an aspiration shaped by living conditions and opinions, and we show the differences between countries instead of a single African average.
- Each country was interviewed at a different moment (2024-2025), and part of the variation in the answers is due to the interviewer.

## Data citation

Afrobarometer Data, 38 countries, Round 10, 2024-2025, available at https://www.afrobarometer.org.
