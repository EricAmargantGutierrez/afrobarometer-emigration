# What drives emigration intentions in Africa?

Visual Analytics final project.

**Authors:** Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534)

We use the Afrobarometer Round 10 survey (38 countries, 50,961 respondents, interviews 2024-2025) to understand which conditions are linked to people considering emigrating, predict emigration intention with machine learning, explain the model with SHAP, and communicate the results with a Tableau story and a Streamlit app.

## Business questions

1. Which countries and regions have the highest emigration intention?
2. What profile do people who consider emigrating have (age, education, employment, urban/rural)?
3. Which factors weigh most: economic hardship, lived poverty, corruption or distrust in institutions?
4. Where do people want to go, and why?

## Data

- **Afrobarometer Round 10 merged data (38 countries)** and its codebook: https://www.afrobarometer.org/data/merged-data/
- The data is in the repo, zipped: `data/raw/AB_R10_merged_38ctry.sav.zip`. The notebook unzips it automatically. In Google Colab, the notebook asks you to upload the `.zip` (or the `.sav`).
- Target: `Q71A` "Considered emigration to other country" (0 = not at all, 1-3 = a little / somewhat / a lot).
- `Q71B` (destination) and `Q72` (reason) are only asked to people who considered emigrating: used in Tableau, never as model features.

## Project structure

```
data/raw/          Afrobarometer Round 10 data (zipped .sav)
data/processed/    clean datasets (individual level and aggregated)
notebooks/         01_data_and_model (data, EDA, model), 02_explainability_shap (SHAP)
models/            saved model and preprocessing
app/               Streamlit app
tableau/           Tableau workbook
report/            final report (PDF)
```

## Workflow

1. Data loading and cleaning
2. Feature engineering and EDA
3. Clean datasets (for the model and for Tableau)
4. Machine learning model
5. Explainability with SHAP
6. Tableau story
7. Streamlit app
8. Report and presentation

## How to run

```bash
pip install -r requirements.txt
jupyter notebook notebooks/
streamlit run app/Home.py
```

Run the notebooks in order (`01`, then `02`). The Streamlit app is still being built.
