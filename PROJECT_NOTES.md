# Project notes

Working notes for the group: goals, decisions, data facts and current status. This file is only for the development phase and will be removed before the final delivery.

## The project
Final project for the Visual Analytics course (4th year, Data Science bachelor, UPF).

**Authors:** Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534).

**Topic:** What drives emigration intentions in Africa? Using Afrobarometer Round 10, we predict whether a person has considered emigrating, explain the drivers with SHAP, and communicate the results with a Tableau story and a Streamlit app.

**Business questions**
1. Which countries and regions have the highest emigration intention?
2. What profile do people who consider emigrating have (age, education, employment, urban/rural)?
3. Which factors weigh most: economic hardship, lived poverty, corruption or distrust in institutions?
4. Where do people want to go, and why?

**Course requirements:** at least 3 of 4 components (Tableau storytelling, Streamlit app, trained ML model, XAI). We do all 4. Deliverables: 3-page PDF report (problem, dataset and EDA, business questions, methodology, conclusions), a runnable .zip, and a 10-minute presentation with questions on course content.

## Coding guidelines
- **Use only what was taught in the course labs.** No deep learning or unusual libraries.
  - EDA: pandas, matplotlib, seaborn, plotly.
  - Preprocessing: `np.where`, `LabelEncoder`, `get_dummies`, `StandardScaler`, `train_test_split` (train/validation/test).
  - Models: `LogisticRegression` (with cutoff choice, classification report, confusion matrix, precision/recall/F1, ROC-AUC), LightGBM, Random Forest.
  - XAI: SHAP as in the class notebook (`shap.Explainer`, summary/beeswarm, bar, scatter/dependence, waterfall, force, decision plots).
  - Streamlit: multipage app, sidebar, widgets, `st.cache_data`, `session_state`, plotly charts.
- Keep explanations simple and the code readable, with markdown sections like the labs.
- Every notebook and deliverable starts with the project title and both authors with their NIAs.
- Frame the topic around aspirations and drivers, not migration as a threat. Show diversity between countries. State that it measures intention (not actual migration) and that SHAP shows associations, not causes.

## Data
- **File:** Afrobarometer Round 10 merged dataset, 38 countries. In the repo: `data/raw/AB_R10_merged_38ctry.sav.zip` (12 MB). On a computer the notebook reads `data/raw/` (the `.sav` if present, otherwise it unzips the zip, skipping `__MACOSX`); the `.sav` (68 MB) is ignored by git. In Colab (`IN_COLAB`) the notebook only installs pyreadstat and asks to upload the `.zip` or `.sav` with `files.upload()`.
- **Codebook:** https://www.afrobarometer.org/wp-content/uploads/2026/10/Merge_Round_10_Codebook_09.09.26.pdf
- **Structure:** 50,961 rows, 425 columns, 38 countries, interviews from Jan 2024 to Sep 2025. Most countries have 1,200 respondents; Ghana, Kenya, Tanzania and Uganda 2,400; Nigeria and South Africa 1,600; Mozambique 1,199, Chad 1,128, Guinea-Bissau 1,034. One row = one person, one column = one question. Answers are numeric codes.
- **Target:** `Q71A` "Considered emigration to other country": 0 Not at all (28,370), 1 A little bit (5,264), 2 Somewhat (4,531), 3 A lot (12,481), 8 Don't know (138), 9 Refused (130), -1 Missing (47). Asked in all 38 countries. Binary target: 1 if Q71A in (1, 2, 3), 0 if 0; drop 8, 9, -1 (50,646 valid rows, 44.0% positive, unweighted). Unweighted range by country: Liberia 78.4% to Tanzania 10.1%.
- **Leakage:** `Q71B` (destination: 1 most prominent country in the region 2,614, 2 another country in the region 1,152, 3 elsewhere in Africa 1,171, 4 Europe 6,951, 5 North America 6,534, 6-10 other/outside Africa; 97 not applicable 28,463, 98 refused, 99 don't know) and `Q72` (reason: 1 find work 11,252, 2 economic hardship 4,536, 4 poverty 1,947, 6 business 973, 15 education 863, 18 travel 757...; 100-400 are grouped codes; 9995 other, 9997 not applicable, 9998 refused, 9999 don't know) are only asked to people who considered emigrating. Use them in Tableau only, **never as model features**.
- **Special codes change per variable.** Always check each variable's labels (e.g. Q71A: 8 = don't know, 9 = refused; Q94A: 8 = refused, 9 = don't know; Q96: 98 = refused, 99 = don't know; 97/9997 = not applicable; 9994 = not asked in country; -1 = missing). Turn them into NaN.
- **Planned features:** Q1 age, Q101 gender, Q96 education (0-9), URBRUR (1 urban, 2 rural, 3 peri-urban), REGION, COUNTRY, Q94A employment, Q94B occupation, Q7A-Q7E lived poverty (the dataset already has `LivedPoverty`, the average of the 5 items, and `LivedPoverty_CAT`), Q4A/Q4B/Q5A/Q5B/Q6 economy (Q6's label in the file says "Q5b." by mistake: it is the country's economy in 12 months), Q37A-Q37M trust (13 institutions), Q38A-Q38K/Q39A/Q39B corruption, Q90F/Q90G/Q90J phone, mobile money, internet. DATEINTR is the interview date.
- **Weights:** `withinwt_ea`/`withinwt_hh` for results within a country (Tableau percentages); `Combinwt_old_ea`/`Combinwt_new_hh` (note the capital C) for averages across countries. Not used to train the model.
- **Optional:** Round 7 (2016-2018) only for a "then vs now" Tableau view.

## Repo structure
```
data/raw/          zipped Afrobarometer file
data/processed/    clean datasets (individual level for the model, aggregated for Tableau)
notebooks/         01_data_and_model.ipynb (data, EDA, model), 02_explainability_shap.ipynb (SHAP)
models/            saved model and preprocessing
app/               Streamlit app
tableau/           Tableau workbook
report/            final report
```
GitHub: https://github.com/EricAmargantGutierrez/afrobarometer-emigration

## Project parts
1. Data loading and cleaning (`01_data_and_model.ipynb`, sections 1-2).
2. Feature engineering and EDA (`01_data_and_model.ipynb`, sections 3-4).
3. Clean datasets: individual CSV for the model, aggregated weighted CSV for Tableau (`01_data_and_model.ipynb`, section 5).
4. ML model: logistic regression baseline vs LightGBM/Random Forest, tuning, cutoff, evaluation also by country, saved model (`01_data_and_model.ipynb`, sections 6-7).
5. Explainability with SHAP (`02_explainability_shap.ipynb`).
6. Tableau story.
7. Streamlit app.
8. Report (problem, dataset and EDA, business questions, methodology, model results, XAI findings, Tableau insights, conclusions) and presentation.

## Current status
- Proposal slide approved by the tutor.
- Repo created. Notebook `01_data_and_model.ipynb`: section 0 (setup) and section 1 (load and inspect) written and run on the real data, findings in the 1.6 notes; sections 2-7 are placeholders. `02_explainability_shap.ipynb` only has the title and authors.
- **Next step:** write section 2 (cleaning): special codes to NaN per variable, binary target, choose the trust/corruption sub-questions.
