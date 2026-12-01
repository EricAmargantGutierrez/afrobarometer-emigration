# Models

Created by `notebooks/01_data_and_model.ipynb` (section 7).

| File | Content |
|---|---|
| `lightgbm_model.pkl` | **final model**: LightGBM classifier (31 leaves, learning rate 0.03, 600 trees). Test ROC-AUC 0.789 |
| `logistic_regression.pkl` | baseline: dictionary with the `LogisticRegression` (`'model'`) and its `StandardScaler` (`'scaler'`). Test ROC-AUC 0.778 |
| `model_info.json` | everything needed to use the models: feature names, country columns, country -> column names, medians for missing values, cutoff, test AUC, LightGBM parameters and library versions |

## What the model predicts

The probability that a person **has considered emigrating** (a little, somewhat or a lot) from 26 personal features and their country. With the cutoff in `model_info['cutoff']` (0.46, chosen to maximise the macro F1 on the validation set) the probability becomes a 0/1 prediction.

The input is always: `model_info['features']` (26 columns, described in [`data/README.md`](../data/README.md)) followed by `model_info['country_columns']` (38 columns of 0/1), in this order and without missing values.

## Use it for SHAP

```python
import json, pickle
import pandas as pd

with open('models/lightgbm_model.pkl', 'rb') as f:
    model = pickle.load(f)
with open('models/model_info.json') as f:
    info = json.load(f)

test = pd.read_csv('data/processed/model_test_set.csv')
X_test = test[info['features'] + info['country_columns']]   # already without missing values
y_test = test['considered']

proba = model.predict_proba(X_test)[:, 1]                   # gives test ROC-AUC 0.789
```

`test['country']` lets you group the explanations by country. To explain only the personal features, you can sum the SHAP values of the 38 country columns into a single "country" value.

## Use it to predict a new person (Streamlit app)

The new person must be prepared exactly as in training: same columns, same order, country as 0/1 columns, missing values filled with the train medians.

```python
person = {'age': 23, 'female': 1, 'education': 7, 'urban': 1, 'looking_for_work': 1,
          'digital_use': 4, 'trust_institutions': 1.0}       # features not given get the median
country = 'Ghana'

row = pd.DataFrame([person]).reindex(columns=info['features'] + info['country_columns'])
row[info['country_columns']] = 0
row[info['country_to_column'][country]] = 1                   # e.g. "Côte d'Ivoire" -> country_Cote_d_Ivoire
row = row.fillna(info['medians'])

proba = model.predict_proba(row)[:, 1][0]                     # 0.84 for this example
considered = proba >= info['cutoff']
```

## Notes

- If loading a `.pkl` gives version warnings or errors, compare your versions with `info['library_versions']`, or simply run notebook 01 again: it recreates the same models (`random_state=42`).
- The model learns **associations** in survey answers; a prediction is not a cause or a forecast of actual migration.
