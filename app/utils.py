"""Shared helpers for the Streamlit app: paths, cached data and model, labels and the prediction function."""
import json
import pickle
from pathlib import Path

import numpy as np
import pandas as pd
import shap
import streamlit as st

ROOT = Path(__file__).resolve().parent.parent
PROCESSED = ROOT / 'data' / 'processed'
MODELS = ROOT / 'models'

TITLE = 'What drives emigration intentions in Africa?'
AUTHORS = 'Eric Amargant (NIA 284566) · Oriol Carreras (NIA 285534) · Visual Analytics, UPF'

# Readable names of the 26 features (and the country)
LABELS = {
    'age': 'Age', 'female': 'Woman', 'education': 'Education', 'urban': 'Urban area',
    'looking_for_work': 'Looking for work', 'works_part_time': 'Works part time', 'works_full_time': 'Works full time',
    'student': 'Student', 'farmer': 'Farmer', 'homemaker': 'Homemaker', 'digital_use': 'Digital use',
    'computer': 'Computer', 'bank_account': 'Bank account', 'mobile_money': 'Mobile money',
    'lived_poverty': 'Lived poverty', 'living_conditions': 'Own living conditions',
    'living_vs_last_year': 'Living conditions vs last year', 'country_economy': 'Country economy',
    'country_right_direction': 'Country going in right direction', 'trust_institutions': 'Trust in institutions',
    'corruption': 'Perceived corruption', 'government_performance': 'Government performance',
    'feels_unsafe': 'Feels unsafe', 'free_speech': 'Free speech', 'democracy_satisfaction': 'Satisfaction with democracy',
    'social_trust': 'Social trust', 'country': 'Country',
}

FAMILY_COLORS = {'Personal profile': '#4c72b0', 'Economic hardship': '#dd8452',
                 'Views on country and institutions': '#55a868', 'Country': '#999999'}

EDUCATION = ['No formal schooling', 'Informal schooling only', 'Some primary', 'Primary completed',
             'Some secondary', 'Secondary completed', 'Post-secondary (not university)', 'Some university',
             'University completed', 'Post-graduate']
FREQUENCY = ['Never', 'Just once or twice', 'Several times', 'Many times', 'Always']
OWNERSHIP = ['No one in the household', 'Someone else in the household', 'Personally owns']
DIMENSIONS = {'age_group': 'Age group', 'education_level': 'Education', 'gender': 'Gender',
              'area': 'Area', 'employment': 'Employment'}
GROUP_ORDER = {
    'age_group': ['18-24', '25-34', '35-44', '45-54', '55-64', '65+'],
    'education_level': ['No formal', 'Primary', 'Secondary', 'Post-secondary'],
    'gender': ['Man', 'Woman'],
    'area': ['Urban', 'Rural / peri-urban'],
    'employment': ['Not working, not looking', 'Looking for work', 'Part time', 'Full time'],
}
MIN_RESPONDENTS = 50   # smaller groups are hidden (too noisy)


# ------------------------------------------------------------------ data
@st.cache_data
def load_individual():
    return pd.read_csv(PROCESSED / 'emigration_individual.csv')


@st.cache_data
def load_country():
    return pd.read_csv(PROCESSED / 'tableau_country.csv')


@st.cache_data
def load_profiles():
    return pd.read_csv(PROCESSED / 'tableau_profiles.csv')


@st.cache_data
def load_destinations_reasons():
    return pd.read_csv(PROCESSED / 'tableau_destinations_reasons.csv')


@st.cache_data
def load_shap_files():
    return (pd.read_csv(PROCESSED / 'shap_importance.csv'),
            pd.read_csv(PROCESSED / 'shap_country_effect.csv'),
            pd.read_csv(PROCESSED / 'shap_values_test.csv'))


@st.cache_data
def load_test_set():
    return pd.read_csv(PROCESSED / 'model_test_set.csv')


def weighted_pct(df, by, value='considered', weight='weight_all'):
    """Weighted % of `value` = 1 for each group of `by` (several countries -> weight_all)."""
    g = df.assign(_w=df[weight], _wv=df[weight] * df[value]).groupby(by, observed=True)
    return (g['_wv'].sum() / g['_w'].sum() * 100).rename('pct_considered')


@st.cache_data
def africa_overall():
    df = load_individual()
    return float((df['considered'] * df['weight_all']).sum() / df['weight_all'].sum() * 100)


@st.cache_data
def region_rates():
    return weighted_pct(load_individual(), 'african_region').sort_values(ascending=False)


@st.cache_data
def africa_profiles():
    """% considered by profile group for all the countries together (weighted with weight_all)."""
    df = load_individual()
    rows = []
    for dim in DIMENSIONS:
        pct = weighted_pct(df, dim)
        n = df.groupby(dim).size()
        rows.append(pd.DataFrame({'dimension': dim, 'group': pct.index, 'pct_considered': pct.values,
                                  'respondents': n[pct.index].values}))
    return pd.concat(rows, ignore_index=True)


# ------------------------------------------------------------------ model
@st.cache_resource
def load_model():
    with open(MODELS / 'lightgbm_model.pkl', 'rb') as f:
        model = pickle.load(f)
    with open(MODELS / 'model_info.json') as f:
        info = json.load(f)
    return model, info


@st.cache_resource
def load_explainer():
    model, _ = load_model()
    return shap.TreeExplainer(model)


def build_row(person, country, info):
    """Prepare one person exactly as in training: 26 features + 38 country columns, medians for the rest."""
    row = pd.DataFrame([person]).reindex(columns=info['features'] + info['country_columns'])
    row[info['country_columns']] = 0
    row[info['country_to_column'][country]] = 1
    return row.fillna(info['medians']).astype(float)


def predict(person, country):
    """Probability of having considered emigrating, and grouped SHAP values (26 features + country)."""
    model, info = load_model()
    row = build_row(person, country, info)
    proba = float(model.predict_proba(row)[:, 1][0])
    explanation = load_explainer()(row)
    n = len(info['features'])
    values = np.append(explanation.values[0, :n], explanation.values[0, n:].sum())
    shap_values = pd.Series(values, index=info['features'] + ['country'])
    return proba, shap_values, float(explanation.base_values[0])


def predict_all_countries(person):
    """Probability of the same person in each of the 38 countries."""
    model, info = load_model()
    rows = pd.concat([build_row(person, c, info) for c in info['country_to_column']], ignore_index=True)
    return pd.Series(model.predict_proba(rows)[:, 1], index=list(info['country_to_column'])).sort_values()


def keep_profile():
    """Streamlit deletes the value of a widget when a page without that widget runs. Re-assigning the answers
    of the Predict page (keys starting with 'p_') in every page keeps the profile when the user changes page."""
    for key in list(st.session_state):
        if str(key).startswith('p_'):
            st.session_state[key] = st.session_state[key]


def page_header(subtitle):
    keep_profile()
    st.title(TITLE)
    st.caption(AUTHORS)
    st.subheader(subtitle)


def sidebar_note():
    st.sidebar.markdown('---')
    st.sidebar.caption('Data: Afrobarometer Round 10 (2024-2025), 38 countries, 50,646 adults. '
                       'We measure the **intention** to emigrate (having considered it), not actual migration, '
                       'and the model shows **associations**, not causes.')
