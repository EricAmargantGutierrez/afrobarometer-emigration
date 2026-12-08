import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import utils

st.set_page_config(page_title='Explore countries', page_icon='🌍', layout='wide')
utils.page_header('Explore countries')

country = utils.load_country()
profiles = utils.load_profiles()
dest_reasons = utils.load_destinations_reasons()
_, country_effect, _ = utils.load_shap_files()
countries = sorted(country['country'])

# The selected country is kept in session_state, so it is the same in the Predict page
st.session_state.setdefault('selected_country', 'Ghana')


def remember_country():
    st.session_state['selected_country'] = st.session_state['_country_widget']
    st.session_state['p_country'] = st.session_state['_country_widget']   # same country in Predict


st.sidebar.selectbox('Country', countries, index=countries.index(st.session_state['selected_country']),
                     key='_country_widget', on_change=remember_country)
selected = st.session_state['selected_country']
utils.sidebar_note()

tab_one, tab_all = st.tabs([f'🔎 {selected}', '📊 Compare countries'])

# ======================================================================== one country
with tab_one:
    row = country.set_index('country').loc[selected]
    rank = int(country['pct_considered'].rank(ascending=False).loc[country['country'] == selected].iloc[0])
    effect = country_effect.set_index('country').loc[selected, 'mean_country_shap']

    c1, c2, c3, c4 = st.columns(4)
    c1.metric('Considered emigrating', f'{row["pct_considered"]:.1f}%',
              f'{row["pct_considered"] - utils.africa_overall():+.1f} points vs Africa', delta_color='inverse')
    c2.metric(f'Rank of 38 ({row["african_region"]})', f'{rank}')
    c3.metric('Say "a lot"', f'{row["pct_a_lot"]:.1f}%',
              f'{row["pct_a_lot"] / row["pct_considered"] * 100:.0f}% of those who considered', delta_color='off')
    c4.metric('Country effect in the model (SHAP)', f'{effect:+.2f}',
              'pushes up' if effect > 0 else 'pushes down', delta_color='normal' if effect > 0 else 'inverse',
              help='Mean SHAP value of the country (log-odds): how much living in this country raises or lowers '
                   'the prediction compared with people with the same profile elsewhere.')

    # --- intensity
    fig = go.Figure()
    for level, col_name, color in [('Not at all', None, '#d9d9d9'), ('A little bit', 'pct_a_little_bit', '#fdd49e'),
                                   ('Somewhat', 'pct_somewhat', '#fc8d59'), ('A lot', 'pct_a_lot', '#d7301f')]:
        value = 100 - row['pct_considered'] if col_name is None else row[col_name]
        fig.add_trace(go.Bar(x=[value], y=[selected], orientation='h', name=level, marker_color=color,
                             text=f'{value:.0f}%', textposition='inside',
                             hovertemplate=f'{level}: {value:.1f}%<extra></extra>'))
    fig.update_layout(height=170, margin=dict(l=0, r=0, t=30, b=0), xaxis=dict(range=[0, 100], title='% of adults'),
                      barmode='stack', title='Have they considered emigrating?',
                      legend=dict(orientation='h', y=-0.6, traceorder='normal'))
    st.plotly_chart(fig, use_container_width=True)

    # --- profiles
    st.markdown(f'#### Who considers emigrating in {selected}?')
    africa = utils.africa_profiles()
    show_africa = st.checkbox('Compare with all 38 countries', value=True)
    cols = st.columns(3) + st.columns(3)
    for col, dim in zip(cols, ['age_group', 'education_level', 'employment', 'gender', 'area']):
        name = utils.DIMENSIONS[dim]
        d = profiles[(profiles['country'] == selected) & (profiles['dimension'] == dim)
                     & (profiles['respondents'] >= utils.MIN_RESPONDENTS)]
        order = [g for g in utils.GROUP_ORDER[dim] if g in set(d['group'])]
        fig = go.Figure(go.Bar(x=d.set_index('group').loc[order, 'pct_considered'], y=order, orientation='h',
                               name=selected, marker_color='#4c72b0',
                               customdata=d.set_index('group').loc[order, 'respondents'],
                               hovertemplate='%{y}: %{x:.1f}% (%{customdata} people)<extra></extra>'))
        if show_africa:
            a = africa[africa['dimension'] == dim].set_index('group').reindex(order)
            fig.add_trace(go.Scatter(x=a['pct_considered'], y=order, mode='markers', name='All countries',
                                     marker=dict(color='black', symbol='line-ns-open', size=14, line_width=2),
                                     hovertemplate='All countries: %{x:.1f}%<extra></extra>'))
        fig.update_layout(title=name, height=300, margin=dict(l=0, r=10, t=40, b=0), showlegend=False,
                          xaxis=dict(range=[0, 100], title='%'), yaxis=dict(autorange='reversed'))
        col.plotly_chart(fig, use_container_width=True)
    st.caption(f'Weighted %. Groups with fewer than {utils.MIN_RESPONDENTS} respondents are hidden. '
               + ('The black line is the value for all 38 countries together.' if show_africa else ''))

    # --- destinations and reasons
    st.markdown(f'#### Where would they go, and why? ({selected})')
    st.caption('Only people who considered emigrating. Weighted % of their answers.')
    cd, cr = st.columns(2)
    for col, question, title, color in [(cd, 'destination', 'Most likely destination', '#55a868'),
                                        (cr, 'reason', 'Main reason', '#dd8452')]:
        d = (dest_reasons[(dest_reasons['country'] == selected) & (dest_reasons['question'] == question)]
             .sort_values('pct').tail(8))
        fig = px.bar(d, x='pct', y='answer', orientation='h', text='pct', labels={'pct': '%', 'answer': ''})
        fig.update_traces(texttemplate='%{text:.0f}%', textposition='outside', marker_color=color)
        fig.update_layout(title=title, height=360, margin=dict(l=0, r=0, t=40, b=0),
                          xaxis_range=[0, max(d['pct'].max() * 1.2, 10)])
        col.plotly_chart(fig, use_container_width=True)

# ======================================================================== all countries
with tab_all:
    st.markdown('#### Ranking')
    color_by = st.radio('Colour by', ['African region', 'Intensity (a little / somewhat / a lot)'], horizontal=True)
    ranked = country.sort_values('pct_considered')
    order = list(ranked['country'])
    fig = go.Figure()
    if color_by == 'African region':
        palette = dict(zip(sorted(country['african_region'].unique()), px.colors.qualitative.Set2))
        for region, color in palette.items():
            d = ranked[ranked['african_region'] == region]
            fig.add_trace(go.Bar(x=d['pct_considered'], y=d['country'], orientation='h', name=region,
                                 marker_color=color, hovertemplate='%{y}: %{x:.1f}%<extra></extra>'))
        fig.update_layout(barmode='overlay', xaxis_title='% considered emigrating')
    else:
        for level, col_name, color in [('A little bit', 'pct_a_little_bit', '#fdd49e'),
                                       ('Somewhat', 'pct_somewhat', '#fc8d59'), ('A lot', 'pct_a_lot', '#d7301f')]:
            fig.add_trace(go.Bar(x=ranked[col_name], y=ranked['country'], orientation='h', name=level,
                                 marker_color=color, hovertemplate='%{y}: %{x:.1f}%<extra></extra>'))
        fig.update_layout(barmode='stack', xaxis_title='% of adults')
    fig.update_yaxes(categoryorder='array', categoryarray=order)
    fig.add_vline(utils.africa_overall(), line_dash='dash', line_color='grey',
                  annotation_text=f'All countries {utils.africa_overall():.1f}%')
    fig.update_layout(height=850, margin=dict(l=0, r=0, t=30, b=0))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('#### What goes with a high intention between countries?')
    options = {'mean_trust_institutions': 'Trust in institutions (0-3)', 'mean_corruption': 'Perceived corruption (0-3)',
               'mean_digital_use': 'Digital use (0-4)', 'mean_lived_poverty': 'Lived poverty (0-4)',
               'mean_government_performance': 'Government performance (1-4)', 'mean_feels_unsafe': 'Feels unsafe (0-4)',
               'mean_age': 'Mean age', 'mean_education': 'Education (0-9)'}
    x = st.selectbox('Country average of...', list(options), format_func=options.get)
    r = country[[x, 'pct_considered']].corr().iloc[0, 1]
    fig = px.scatter(country, x=x, y='pct_considered', color='african_region', hover_name='country', text='iso3',
                     color_discrete_sequence=px.colors.qualitative.Set2,
                     labels={x: options[x], 'pct_considered': '% considered emigrating', 'african_region': 'Region'})
    fig.update_traces(textposition='top center', marker_size=11)
    slope, intercept = np.polyfit(country[x], country['pct_considered'], 1)   # least-squares line
    xs = np.array([country[x].min(), country[x].max()])
    fig.add_trace(go.Scatter(x=xs, y=slope * xs + intercept, mode='lines', name='Trend',
                             line=dict(color='black', dash='dash')))
    fig.update_layout(height=520, title=f'One point per country · correlation r = {r:.2f}')
    st.plotly_chart(fig, use_container_width=True)
    st.caption('Countries with lower trust in institutions (r = -0.39) and more perceived corruption (r = 0.43) have '
               'more emigration intention. These are associations between country averages, not causes.')
