# What drives emigration intentions in Africa?

Visual Analytics final project. We use the Afrobarometer Round 10 survey (38 countries, 45,600 respondents, 2024-2025) to understand which conditions are linked to people considering emigrating, predict emigration intention with machine learning, explain the model with SHAP, and communicate the results with a Tableau story and a Streamlit app.

## Business questions

1. Which countries and regions have the highest emigration intention?
2. What profile do people who consider emigrating have (age, education, employment, urban/rural)?
3. Which factors weigh most: economic hardship, lived poverty, corruption or distrust in institutions?
4. Where do people want to go, and why?

## Data

- **Afrobarometer Round 10 merged data (38 countries)** and its codebook: https://www.afrobarometer.org/data/merged-data/
- Download the `.sav` file and put it in `data/raw/`.
- Target: `Q71A` "Considered emigration to other country" (0 = not at all, 1-3 = a little / somewhat / a lot).
- `Q71B` (destination) and `Q72` (reason) are only asked to people who considered emigrating: used in Tableau, never as model features.

## Project structure

```
data/raw/          original Afrobarometer files (.sav)
data/processed/    clean datasets (individual level and aggregated)
notebooks/         01 load and inspect, 02 cleaning, 03 EDA, 04 model, 05 SHAP
models/            saved model and preprocessing
app/               Streamlit app
tableau/           Tableau workbook
report/            final report (PDF)
```

## Workflow

| Part | Tasks |
|---|---|
| Part 1 | Loading, cleaning, feature engineering, EDA, clean datasets, ML model, saved model |
| Part 2 | SHAP, Tableau story, Streamlit app |

## How to run

```bash
pip install -r requirements.txt
jupyter notebook notebooks/
streamlit run app/Home.py
```
