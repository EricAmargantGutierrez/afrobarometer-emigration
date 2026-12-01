# Project notes

Working notes for the group: goals, decisions, data facts and current status. This file is only for the development phase and will be removed before the final delivery.

- **Authors:** Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534)
- **Course:** Visual Analytics, Universitat Pompeu Fabra (UPF)
- **GitHub:** https://github.com/EricAmargantGutierrez/afrobarometer-emigration

---

## 1. The project

**Topic:** What drives emigration intentions in Africa? Using Afrobarometer Round 10, we predict whether a person has considered emigrating, explain the drivers with SHAP, and communicate the results with a Tableau story and a Streamlit app.

**Business questions**
1. Which countries and African regions (West, Central, East, North, Southern) have the highest emigration intention?
2. What profile do people who consider emigrating have (age, education, employment, urban/rural)?
3. Which factors weigh most: personal profile (age, education, connectivity), economic hardship, or views on institutions and corruption?
4. Where do people want to go, and why?

**Course requirements:** at least 3 of 4 components (Tableau storytelling, Streamlit app, trained ML model, XAI). We do all 4.

| Deliverable | Content |
|---|---|
| Report | 3-page PDF with these 5 sections (official guidelines): **Problem statement** (the problem we explore), **Dataset overview** (dataset, source and basic exploratory analysis), **Business questions and objectives**, **Methodology** (e.g. ML model with explainability, results presented with Streamlit or Tableau), **Conclusions** (findings and key insights). Model results go inside Methodology and Conclusions (no separate section) |
| Executable project | `.zip` with all the files needed to run the work: the main analysis and the tools that answer the business questions (at least 3 of: Tableau storytelling, Streamlit app, trained ML model, XAI) |
| Presentation | online, in a session a few days after submitting the files (links and time slots shared after submission). 10 minutes per group, with supporting material (slides, Tableau dashboards, Streamlit app...). A couple of questions about course content |

## 2. Project parts

| # | Part | Where | Status |
|---|---|---|---|
| 1 | Data loading and cleaning | `01_data_and_model.ipynb`, sections 1-2 | done |
| 2 | Feature engineering and EDA | `01_data_and_model.ipynb`, sections 3-4 | done |
| 3 | Clean datasets for the model, SHAP, the app and Tableau | `01_data_and_model.ipynb`, section 5 | done |
| 4 | ML model and saved model | `01_data_and_model.ipynb`, sections 6-7 | done |
| 5 | Explainability with SHAP | `02_explainability_shap.ipynb` | to do |
| 6 | Tableau story | `tableau/` | to do |
| 7 | Streamlit app | `app/` | to do |
| 8 | Report and presentation | `report/` | to do |

## 3. Coding guidelines

- **Use only what was taught in the course labs.** No deep learning or unusual libraries.

| Step | Tools |
|---|---|
| EDA | pandas, matplotlib, seaborn, plotly |
| Preprocessing | `np.where`, `LabelEncoder`, `get_dummies`, `StandardScaler`, `train_test_split` (train / validation / test) |
| Models | `LogisticRegression` (cutoff choice, classification report, confusion matrix, precision / recall / F1, ROC-AUC), LightGBM, Random Forest |
| XAI | SHAP as in the class notebook: `shap.Explainer`, summary / beeswarm, bar, scatter / dependence, waterfall, force, decision plots |
| Streamlit | multipage app, sidebar, widgets, `st.cache_data`, `session_state`, plotly charts |

- Keep explanations simple and the code readable, with markdown sections like the labs.
- Like in the labs, every table or chart is followed by a short markdown cell with what we learn from it (with the real numbers).
- Notebooks are designed for Colab: the user downloads the data zip from GitHub and uploads it when the notebook asks (`files.upload()`). Locally they read `data/raw/`. Notebooks are saved **with their outputs**, so they can be read on GitHub without running them.
- Every notebook and deliverable starts with the project title and both authors with their NIAs.
- Frame the topic around aspirations and drivers, not migration as a threat. Show diversity between countries. State that we measure intention (not actual migration) and that the model and SHAP show associations, not causes.

## 4. Data facts

**File.** `data/raw/AB_R10_merged_38ctry.sav.zip` (12 MB, in git); the unzipped `.sav` (68 MB) is ignored by git. Codebook: https://www.afrobarometer.org/wp-content/uploads/2026/10/Merge_Round_10_Codebook_09.09.26.pdf

**Structure.** 50,961 rows (one per person), 425 columns, answers stored as numeric codes. 38 countries, 5 African regions (`COUNTRY.BY.REGION`: West 14 countries, East 7, Southern 10, North 3, Central 4). Most countries have 1,200 respondents; Ghana, Kenya, Tanzania and Uganda 2,400; Nigeria and South Africa 1,600; Mozambique 1,199, Chad 1,128, Guinea-Bissau 1,034. Each country was interviewed in a different period between January 2024 and September 2025.

**Target `Q71A`.** 0 not at all 28,370; 1 a little 5,264; 2 somewhat 4,531; 3 a lot 12,481; 8/9/-1 = 315 dropped (147 in Mozambique). Binary target `considered` = 1 if 1-3. 50,646 rows, 44.0% positive (unweighted), **45.6% weighted**. A stricter target ("a lot" vs rest) gives almost the same model AUC, so we keep the simple one.

**Special codes.** They change per variable; the notebook finds them from the value labels (missing, refused, don't know, not applicable, not asked, can't determine). "Not asked in country" appears as 94 or 9994. Age also needs 998/999 by hand.

**Weights.** `withinwt_hh` (`weight_country`) for percentages inside a country, `Combinwt_new_hh` (`weight_all`) for percentages over several countries. They change country percentages by at most 5.6 points (Guinea-Bissau). Not used for training.

**Data quality.** Strong interviewer effect (the interviewer predicts the answer better than the country, partly because each interviewer covers specific areas): mention as a limitation. LightGBM does not accept accents or symbols in column names (`safe_name()` in the notebook).

## 5. Decisions

| Topic | Decision |
|---|---|
| Leakage | `Q71B` (destination) and `Q72` (reason) only for EDA and Tableau, never as features |
| Not asked in some countries | Drop Q37D-F, Q37K, Q38D, Q38H, Q83B, Q59D-E. Keep Q37A, Q37C, Q38A (missing in one country only, inside indexes) |
| Excluded for being about migration itself | Q64C (moved because of climate change), Q44A (tried to get an ID document) |
| Excluded for other reasons | Q73, Q88D (attitudes towards immigrants), interviewer and survey-process variables, `REGION` (530 categories) |
| Indexes (mean of answered items, at least half answered) | digital use (Q90J, Q65D, Q65E; alpha 0.90), lived poverty (Q7A-E; 0.78), trust in institutions (Q37A, B, C, G, H, I, J; 0.86), corruption (Q38A, B, C, E, F, G; 0.86), government performance (Q47A-J; 0.89), social trust (Q87A-D; 0.79) |
| Other features | age, female, education (0-9), urban, looking for work, part time, full time, student, farmer, homemaker, computer, bank account, mobile money, living conditions, living vs last year, country economy, country right direction (Q3 recoded 0/1), feels unsafe, free speech, democracy satisfaction. 26 features in total |
| Country | One-hot (`get_dummies`) in the model; models without country reported for comparison |
| Missing values | Median of the train set (saved in `models/model_info.json`) |
| Split | 70% train / 15% validation / 15% test, stratified, `random_state=42` |
| Cutoff | Maximise macro F1 on validation: **0.46** |

## 6. Key results (notebook 01)

- **Countries:** from 79% (Guinea-Bissau) to 9% (Tanzania). West Africa 56%, Central 49%, Southern 41%, North 37%, East 33%.
- **Profile:** 18-24: 58%, 65+: 19%; no formal education 33%, post-secondary 57%; students 68%; looking for work 54%; urban 52% vs rural 40%; men 49% vs women 43%. Young + post-secondary: 72%.
- **Factors within countries:** digital use (r = 0.26), age (-0.23), education (0.20) strongest; trust in institutions -0.11, corruption +0.08; hardship ≈ 0.
- **Hardship paradox:** inside each education level, more poverty goes with more intention (e.g. post-secondary 50% to 64%), but the poorest are less educated, so overall the effect disappears. Aspirations need capabilities.
- **Between countries:** trust r = -0.39, corruption r = 0.43, digital use 0.30, lived poverty 0.12.
- **Where and why:** 78% outside Africa (Europe 33%, North America 28%); Southern Africa mainly to South Africa (35%); North Africa to Europe (50%). Reasons 84% economic (find work 50%). By education: post-secondary 36% North America / 11% Africa, primary 19% / 31%; hardship is 44% of reasons with no formal education vs 22% post-secondary; study 11% of reasons for 18-24.
- **Model:** LightGBM (31 leaves, learning rate 0.03, 600 trees) test AUC **0.789**, accuracy 72%; logistic regression 0.778; Random Forest 0.777. Country only 0.678, personal only 0.741, both 0.790 (validation). Gain: country 30%, personal profile 42%, views 22%, hardship 5%. AUC by country 0.60-0.83.

## 7. Files for the next steps

| File | Content |
|---|---|
| `data/processed/emigration_individual.csv` | one row per person: ids, country, region, weights, Q71A level, target, destination, reason, 26 features, groups |
| `data/processed/model_test_set.csv` | test set: features (filled), country columns, target, country name |
| `data/processed/tableau_country.csv` | per country: ISO3 code (all `tableau_*.csv` files have it, for maps), region, n, % considered, % a little / somewhat / a lot, weighted means of the main features |
| `data/processed/tableau_profiles.csv` | country x dimension (age group, education, gender, area, employment) x group: weighted % considered, n |
| `data/processed/tableau_destinations_reasons.csv` | country x question (destination / reason) x answer: weighted % among people who considered emigrating |
| `models/lightgbm_model.pkl`, `models/logistic_regression.pkl`, `models/model_info.json` | final model, baseline + scaler, feature list, country columns, medians, cutoff |

## 8. Current status

- Notebook 01 complete (sections 0-7), run end to end and saved with outputs.
- Documentation for the next steps: `data/README.md` (data dictionary of every exported file) and `models/README.md` (tested code to load the model for SHAP and to prepare a new person for the app). `model_info.json` includes `country_to_column` and `library_versions`.
- Notebook 02 only has the header.
- **Next steps:** SHAP notebook (02) using `models/lightgbm_model.pkl` and `data/processed/model_test_set.csv`; Tableau with the `tableau_*.csv` files; Streamlit app; report.
- Notebook 01 tested in Colab: it works.
- `NEXT_STEPS.md`: guide to continue with SHAP, Tableau, the app and the report.
- **Before the final delivery:** delete `PROJECT_NOTES.md` and `NEXT_STEPS.md`; update the README status and findings (see `NEXT_STEPS.md`, section 8).
