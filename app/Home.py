"""Home page of the Streamlit app. Run from the project folder with:  streamlit run app/Home.py"""
import plotly.express as px
import streamlit as st

import utils

st.set_page_config(page_title='Emigration intentions in Africa', page_icon='🌍', layout='wide')

utils.page_header('Who considers emigrating from Africa, and why?')

country = utils.load_country()
individual = utils.load_individual()
_, info = utils.load_model()

st.markdown(
    'The [Afrobarometer](https://www.afrobarometer.org) survey asked adults in 38 African countries whether they '
    'had considered moving to another country to live. We explore the answers, train a machine learning model that '
    'predicts who has considered it, and explain the model with SHAP.')

# ---------------------------------------------------------------- key numbers
top = country.loc[country['pct_considered'].idxmax()]
bottom = country.loc[country['pct_considered'].idxmin()]
c1, c2, c3, c4 = st.columns(4)
c1.metric('Adults who considered emigrating', f'{utils.africa_overall():.1f}%', help='Weighted, all 38 countries together')
c2.metric(f'Highest: {top["country"]}', f'{top["pct_considered"]:.0f}%')
c3.metric(f'Lowest: {bottom["country"]}', f'{bottom["pct_considered"]:.0f}%')
c4.metric('Model (LightGBM) test ROC-AUC', f'{info["test_auc"]:.3f}')

# ---------------------------------------------------------------- map
st.markdown('### Where is the intention highest?')
col_map, col_region = st.columns([3, 2])

with col_map:
    fig = px.choropleth(country, locations='iso3', color='pct_considered', hover_name='country',
                        hover_data={'iso3': False, 'african_region': True, 'pct_considered': ':.1f',
                                    'respondents': ':,'},
                        color_continuous_scale='YlOrRd', range_color=(0, 80), scope='africa',
                        labels={'pct_considered': '% considered', 'african_region': 'Region',
                                'respondents': 'Respondents'})
    fig.update_geos(showcountries=True, countrycolor='white', showframe=False, bgcolor='rgba(0,0,0,0)',
                    landcolor='#d9d9d9', showocean=False, showlakes=False)
    fig.update_layout(height=560, margin=dict(l=0, r=0, t=10, b=0),
                      coloraxis_colorbar=dict(title='% considered'))
    st.plotly_chart(fig, use_container_width=True)
    st.caption('Grey countries were not surveyed in Round 10. Percentages are weighted to represent the adult '
               'population of each country.')

with col_region:
    regions = utils.region_rates().reset_index()
    regions = regions.sort_values('pct_considered')
    fig = px.bar(regions, x='pct_considered', y='african_region', orientation='h', text='pct_considered',
                 labels={'pct_considered': '% considered', 'african_region': ''})
    fig.update_traces(texttemplate='%{text:.0f}%', textposition='outside', marker_color='#d7301f')
    fig.update_layout(height=280, margin=dict(l=0, r=0, t=30, b=0), title='By African region (weighted)',
                      xaxis_range=[0, 70])
    st.plotly_chart(fig, use_container_width=True)

    st.markdown(
        f'- **{utils.africa_overall():.1f}%** of adults have considered emigrating, but the share goes from '
        f'**{top["pct_considered"]:.0f}% in {top["country"]}** to **{bottom["pct_considered"]:.0f}% in '
        f'{bottom["country"]}**.\n'
        '- **West Africa** has the highest intention and **East Africa** the lowest, but countries differ a lot '
        'inside each region.')

# ---------------------------------------------------------------- findings
st.markdown('### Main findings')
f1, f2, f3, f4 = st.columns(4)
with f1:
    st.markdown('**1. Where**')
    st.markdown('West Africa 56%, East Africa 33%. From 79% in Guinea-Bissau to 9% in Tanzania.')
with f2:
    st.markdown('**2. Who**')
    st.markdown('Young (58% of 18-24 year olds), educated, connected, students and people looking for work; '
                'men and urban residents a bit more.')
with f3:
    st.markdown('**3. Why (the model)**')
    st.markdown('Personal profile 55% of the SHAP importance, country 20%, views on institutions 19%, '
                'hardship 6%. More poverty raises the intention once we compare people with the same resources.')
with f4:
    st.markdown('**4. Where to and what for**')
    st.markdown('78% would leave Africa (Europe 33%, North America 28%). 84% give economic reasons, '
                'mainly finding work.')

st.markdown('### How to use this app')
st.markdown(
    '- **Explore countries:** the rate, profile, destinations and reasons of each country, and how countries compare.\n'
    '- **Predict:** describe a person and get the probability that they have considered emigrating, with the '
    'SHAP explanation of why.\n'
    '- **About the model:** how good the model is, what drives it and its limitations.')

utils.sidebar_note()
