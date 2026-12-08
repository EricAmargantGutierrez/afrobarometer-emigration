import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import utils

st.set_page_config(page_title='Predict', page_icon='🌍', layout='wide')
utils.page_header('Predict: would this person consider emigrating?')

model, info = utils.load_model()
country_table = utils.load_country().set_index('country')
countries = sorted(info['country_to_column'])
med = info['medians']

DIGITAL = ['Never', 'Less than once a month', 'A few times a month', 'A few times a week', 'Every day']
TRUST = ['Not at all', 'Just a little', 'Somewhat', 'A lot']
CORRUPTION = ['None of them', 'Some of them', 'Most of them', 'All of them']
CONDITIONS = ['Very bad', 'Fairly bad', 'Neither good nor bad', 'Fairly good', 'Very good']
PERFORMANCE = ['Very badly', 'Fairly badly', 'Fairly well', 'Very well']
EMPLOYMENT = ['Not working, not looking', 'Looking for work', 'Part time', 'Full time']
OCCUPATION = ['Other / none', 'Student', 'Farmer / fisher', 'Homemaker']

# ------------------------------------------------------------------ widget state
# Default answers: the median person of the training data (and the country chosen in "Explore countries")
DEFAULTS = {
    'p_country': st.session_state.get('selected_country', 'Ghana'), 'p_age': 35, 'p_gender': 'Woman',
    'p_education': utils.EDUCATION[int(med['education'])],
    'p_area': 'Rural / peri-urban', 'p_employment': EMPLOYMENT[0], 'p_occupation': OCCUPATION[0],
    'p_digital': DIGITAL[int(med['digital_use'])], 'p_poverty': utils.FREQUENCY[1],
    'p_trust': TRUST[1], 'p_unsafe': utils.FREQUENCY[int(med['feels_unsafe'])],
    'p_computer': utils.OWNERSHIP[int(med['computer'])], 'p_bank': utils.OWNERSHIP[int(med['bank_account'])],
    'p_mobile_money': utils.OWNERSHIP[int(med['mobile_money'])], 'p_corruption': CORRUPTION[1],
    'p_social_trust': TRUST[2], 'p_living': CONDITIONS[int(med['living_conditions']) - 1],
    'p_government': PERFORMANCE[int(med['government_performance']) - 1],
}
PRESETS = {
    'Young graduate looking for work': {
        'p_age': 25, 'p_gender': 'Man', 'p_education': utils.EDUCATION[8], 'p_area': 'Urban',
        'p_employment': 'Looking for work', 'p_occupation': 'Other / none', 'p_digital': DIGITAL[4],
        'p_poverty': utils.FREQUENCY[2], 'p_trust': TRUST[1], 'p_unsafe': utils.FREQUENCY[2],
        'p_computer': utils.OWNERSHIP[2], 'p_bank': utils.OWNERSHIP[2], 'p_mobile_money': utils.OWNERSHIP[2]},
    'Older rural farmer': {
        'p_age': 65, 'p_gender': 'Woman', 'p_education': utils.EDUCATION[0], 'p_area': 'Rural / peri-urban',
        'p_employment': 'Full time', 'p_occupation': 'Farmer / fisher', 'p_digital': DIGITAL[0],
        'p_poverty': utils.FREQUENCY[1], 'p_trust': TRUST[3], 'p_unsafe': utils.FREQUENCY[0],
        'p_computer': utils.OWNERSHIP[0], 'p_bank': utils.OWNERSHIP[0], 'p_mobile_money': utils.OWNERSHIP[0]},
}

for key, value in DEFAULTS.items():
    st.session_state.setdefault(key, value)
# Streamlit forgets widget values when you change page; re-assigning them keeps the profile
for key in DEFAULTS:
    st.session_state[key] = st.session_state[key]
st.session_state.setdefault('saved_profiles', [])


def apply_preset(name):
    st.session_state.update(DEFAULTS | PRESETS[name] | {'p_country': st.session_state['p_country']})


def reset():
    st.session_state.update(DEFAULTS | {'p_country': st.session_state['p_country']})


# ------------------------------------------------------------------ inputs (sidebar)
st.sidebar.markdown('**Start from an example**')
for name in PRESETS:
    st.sidebar.button(name, on_click=apply_preset, args=(name,), use_container_width=True)
st.sidebar.button('Reset to the median person', on_click=reset, use_container_width=True)
utils.sidebar_note()

st.markdown('Describe a person with the answers below. The model gives the probability that this person has '
            '**considered emigrating** (a little, somewhat or a lot), and SHAP explains which answers push it up or '
            'down. Answers you do not change keep the value of the median person in the survey.')

with st.container(border=True):
    st.markdown('**Who is the person?**')
    c1, c2, c3, c4 = st.columns(4)
    c1.selectbox('Country', countries, key='p_country')
    c1.slider('Age', 18, 90, key='p_age')
    c2.radio('Gender', ['Man', 'Woman'], key='p_gender', horizontal=True)
    c2.radio('Area', ['Urban', 'Rural / peri-urban'], key='p_area', horizontal=True)
    c3.selectbox('Education', utils.EDUCATION, key='p_education')
    c3.selectbox('Employment', EMPLOYMENT, key='p_employment')
    c4.selectbox('Main occupation', OCCUPATION, key='p_occupation')
    c4.select_slider('Uses the internet / social media for news', DIGITAL, key='p_digital')

    st.markdown('**Living conditions and opinions**')
    c1, c2, c3 = st.columns(3)
    c1.select_slider('Went without food, water, medicine, fuel or cash income (past year)', utils.FREQUENCY,
                     key='p_poverty')
    c2.select_slider('Trust in institutions (president, parliament, police, courts...)', TRUST, key='p_trust')
    c3.select_slider('Felt unsafe walking in the neighbourhood (past year)', utils.FREQUENCY, key='p_unsafe')

    with st.expander('More answers (optional)'):
        c1, c2, c3, c4 = st.columns(4)
        c1.selectbox('Computer', utils.OWNERSHIP, key='p_computer')
        c1.selectbox('Bank account', utils.OWNERSHIP, key='p_bank')
        c2.selectbox('Mobile money account', utils.OWNERSHIP, key='p_mobile_money')
        c2.select_slider('Own living conditions', CONDITIONS, key='p_living')
        c3.select_slider('How many officials are corrupt', CORRUPTION, key='p_corruption')
        c3.select_slider('Trust in other people (relatives, neighbours...)', TRUST, key='p_social_trust')
        c4.select_slider('Government handles the problems of the country', PERFORMANCE, key='p_government')

s = st.session_state
selected_country = s['p_country']
st.session_state['selected_country'] = selected_country       # shared with "Explore countries"

person = {
    'age': s['p_age'], 'female': int(s['p_gender'] == 'Woman'), 'education': utils.EDUCATION.index(s['p_education']),
    'urban': int(s['p_area'] == 'Urban'),
    'looking_for_work': int(s['p_employment'] == 'Looking for work'),
    'works_part_time': int(s['p_employment'] == 'Part time'),
    'works_full_time': int(s['p_employment'] == 'Full time'),
    'student': int(s['p_occupation'] == 'Student'), 'farmer': int(s['p_occupation'] == 'Farmer / fisher'),
    'homemaker': int(s['p_occupation'] == 'Homemaker'),
    'digital_use': DIGITAL.index(s['p_digital']), 'lived_poverty': utils.FREQUENCY.index(s['p_poverty']),
    'trust_institutions': TRUST.index(s['p_trust']), 'feels_unsafe': utils.FREQUENCY.index(s['p_unsafe']),
    'computer': utils.OWNERSHIP.index(s['p_computer']), 'bank_account': utils.OWNERSHIP.index(s['p_bank']),
    'mobile_money': utils.OWNERSHIP.index(s['p_mobile_money']),
    'living_conditions': CONDITIONS.index(s['p_living']) + 1, 'corruption': CORRUPTION.index(s['p_corruption']),
    'social_trust': TRUST.index(s['p_social_trust']),
    'government_performance': PERFORMANCE.index(s['p_government']) + 1,
}   # the other 5 features (country economy, direction, free speech, democracy, living vs last year) get the median

proba, shap_values, base_value = utils.predict(person, selected_country)
country_rate = country_table.loc[selected_country, 'pct_considered']

# ------------------------------------------------------------------ result
st.markdown('### Result')
col_gauge, col_text = st.columns([1, 2])
with col_gauge:
    fig = go.Figure(go.Indicator(
        mode='gauge+number', value=proba * 100, number={'suffix': '%', 'valueformat': '.0f'},
        title={'text': 'Probability', 'font': {'size': 16}},
        gauge={'axis': {'range': [0, 100]}, 'bar': {'color': '#d7301f' if proba >= info['cutoff'] else '#4c72b0'},
               'threshold': {'line': {'color': 'black', 'width': 3}, 'value': country_rate},
               'steps': [{'range': [0, 100], 'color': '#f0f0f0'}]}))
    fig.update_layout(height=280, margin=dict(l=20, r=20, t=60, b=0))
    st.plotly_chart(fig, use_container_width=True)
    st.caption(f'Black line: {country_rate:.0f}% of adults in {selected_country} considered emigrating.')

with col_text:
    verdict = 'has considered emigrating' if proba >= info['cutoff'] else 'has not considered emigrating'
    st.markdown(f'With a probability of **{proba:.0%}**, the model predicts that this person **{verdict}** '
                f'(cutoff {info["cutoff"]:.2f}). The average person in {selected_country} is at '
                f'**{country_rate:.0f}%**.')
    personal = shap_values.drop('country')
    up = personal[personal > 0.05].sort_values(ascending=False).head(3)
    down = personal[personal < -0.05].sort_values().head(3)
    if len(up):
        st.markdown('⬆️ **Pushes up:** ' + ', '.join(f'{utils.LABELS[f].lower()} ({v:+.2f})' for f, v in up.items()))
    if len(down):
        st.markdown('⬇️ **Pushes down:** ' + ', '.join(f'{utils.LABELS[f].lower()} ({v:+.2f})' for f, v in down.items()))
    c = shap_values['country']
    st.markdown(f'🌍 **Country:** living in {selected_country} {"raises" if c > 0 else "lowers"} the prediction by '
                f'{abs(c):.2f} log-odds compared with the same person in an average country.')

    if st.button('💾 Save this profile to compare'):
        s['saved_profiles'].append({'country': selected_country, 'age': s['p_age'], 'gender': s['p_gender'],
                                    'education': s['p_education'], 'employment': s['p_employment'],
                                    'digital use': s['p_digital'], 'probability': f'{proba:.0%}'})

# ------------------------------------------------------------------ SHAP waterfall
st.markdown('### Why? The SHAP explanation')
n_show = st.slider('Answers to show', 5, 26, 10)
order = shap_values.abs().sort_values(ascending=False).index
shown, rest = order[:n_show], order[n_show:]
labels = [utils.LABELS[f] + (f' = {selected_country}' if f == 'country' else '') for f in shown]
values = list(shap_values[shown].values)
if len(rest):
    labels.append(f'{len(rest)} other answers')
    values.append(shap_values[rest].sum())

fig = go.Figure(go.Waterfall(
    orientation='h', y=['Average prediction'] + labels[::-1] + ['This person'],
    x=[base_value] + values[::-1] + [0], measure=['absolute'] + ['relative'] * len(values) + ['total'],
    text=[f'{base_value:.2f}'] + [f'{v:+.2f}' for v in values[::-1]] + [f'{base_value + sum(values):.2f}'],
    textposition='outside', increasing={'marker': {'color': '#ff0d57'}},
    decreasing={'marker': {'color': '#1e88e5'}}, totals={'marker': {'color': '#555555'}},
    connector={'line': {'color': '#bbbbbb'}}))
fig.update_layout(height=120 + 32 * len(labels), margin=dict(l=0, r=40, t=10, b=0),
                  xaxis_title='log-odds (0 = probability 50%; +1 is about +20 points around 50%)')
st.plotly_chart(fig, use_container_width=True)
st.caption(f'The model starts from the average prediction ({base_value:.2f} log-odds = '
           f'{1 / (1 + np.exp(-base_value)):.0%}) and each answer adds (red) or subtracts (blue) its SHAP value, '
           f'until it reaches this person ({base_value + shap_values.sum():.2f} log-odds = {proba:.0%}). '
           'SHAP shows what the model learned from the survey: associations, not causes.')

# ------------------------------------------------------------------ same person, other countries
st.markdown('### The same person in every country')
all_countries = utils.predict_all_countries(person) * 100
fig = go.Figure(go.Bar(x=all_countries.values, y=all_countries.index, orientation='h',
                       marker_color=['#d7301f' if c == selected_country else '#9ecae1' for c in all_countries.index],
                       hovertemplate='%{y}: %{x:.0f}%<extra></extra>'))
fig.add_vline(info['cutoff'] * 100, line_dash='dash', annotation_text='cutoff')
fig.update_layout(height=800, margin=dict(l=0, r=0, t=10, b=0), xaxis=dict(range=[0, 100], title='probability (%)'))
st.plotly_chart(fig, use_container_width=True)
st.caption(f'Only the country changes. With this profile, the probability goes from {all_countries.min():.0f}% '
           f'({all_countries.idxmin()}) to {all_countries.max():.0f}% ({all_countries.idxmax()}).')

if s['saved_profiles']:
    st.markdown('### Saved profiles')
    st.dataframe(pd.DataFrame(s['saved_profiles']), use_container_width=True, hide_index=True)
    if st.button('Clear saved profiles'):
        s['saved_profiles'] = []
        st.rerun()
