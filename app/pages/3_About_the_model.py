import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from sklearn.metrics import confusion_matrix, f1_score, precision_score, recall_score, roc_auc_score, roc_curve

import utils

st.set_page_config(page_title='About the model', page_icon='🌍', layout='wide')
utils.page_header('About the model')
utils.sidebar_note()

model, info = utils.load_model()
importance, country_effect, shap_test = utils.load_shap_files()


@st.cache_data
def test_predictions():
    test = utils.load_test_set()
    proba = model.predict_proba(test[info['features'] + info['country_columns']])[:, 1]
    return test['considered'].values, proba


y_test, proba = test_predictions()

st.markdown(
    '**Task:** predict whether a person has considered emigrating (1 = a little, somewhat or a lot; 0 = not at all) '
    'from 26 answers about their profile, living conditions and opinions, plus their country. '
    '**Final model:** LightGBM (600 trees, 31 leaves, learning rate 0.03), trained on 70% of the people, tuned on '
    '15% (validation) and evaluated on the last 15% (test, 7,597 people never seen during training).')

tab_perf, tab_shap, tab_limits = st.tabs(['📈 Performance', '🔍 What drives the model (SHAP)', '⚠️ Limitations'])

# ======================================================================== performance
with tab_perf:
    cutoff = st.slider('Cutoff (a person is predicted as "considered" when the probability is above it)',
                       0.10, 0.90, float(info['cutoff']), 0.01,
                       help=f'We chose {info["cutoff"]} because it maximises the macro F1 on the validation set.')
    pred = (proba >= cutoff).astype(int)
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.metric('ROC-AUC', f'{roc_auc_score(y_test, proba):.3f}', help='Does not depend on the cutoff')
    c2.metric('Accuracy', f'{(pred == y_test).mean():.1%}')
    c3.metric('Precision', f'{precision_score(y_test, pred, zero_division=0):.1%}',
              help='Of the people predicted as "considered", how many really did')
    c4.metric('Recall', f'{recall_score(y_test, pred):.1%}', help='Of the people who considered it, how many we find')
    c5.metric('Macro F1', f'{f1_score(y_test, pred, average="macro"):.3f}')

    col_roc, col_cm = st.columns(2)
    with col_roc:
        fpr, tpr, thr = roc_curve(y_test, proba)
        k = np.argmin(np.abs(thr - cutoff))
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=fpr, y=tpr, mode='lines', name='LightGBM', line=dict(color='#d7301f', width=3)))
        fig.add_trace(go.Scatter(x=[0, 1], y=[0, 1], mode='lines', name='Random', line=dict(dash='dash', color='grey')))
        fig.add_trace(go.Scatter(x=[fpr[k]], y=[tpr[k]], mode='markers', name=f'cutoff {cutoff:.2f}',
                                 marker=dict(size=12, color='black')))
        fig.update_layout(title='ROC curve (test set)', xaxis_title='False positive rate',
                          yaxis_title='True positive rate (recall)', height=420, legend=dict(x=0.6, y=0.1))
        st.plotly_chart(fig, use_container_width=True)
    with col_cm:
        cm = confusion_matrix(y_test, pred)
        fig = px.imshow(cm, text_auto=',', color_continuous_scale='Blues',
                        x=['Predicted: not at all', 'Predicted: considered'],
                        y=['Real: not at all', 'Real: considered'])
        fig.update_layout(title=f'Confusion matrix (cutoff {cutoff:.2f})', height=420, coloraxis_showscale=False)
        st.plotly_chart(fig, use_container_width=True)

    st.markdown('#### Model comparison')
    c1, c2 = st.columns(2)
    c1.dataframe(pd.DataFrame({'Model': ['Logistic regression (baseline)', 'Random Forest', 'LightGBM (final)'],
                               'Test ROC-AUC': [0.778, 0.777, 0.789]}), hide_index=True, use_container_width=True)
    c2.dataframe(pd.DataFrame({'LightGBM with...': ['Country only', 'Personal features only', 'Both'],
                               'Validation ROC-AUC': [0.678, 0.741, 0.790]}), hide_index=True, use_container_width=True)
    st.markdown('The person matters more than the country, but both are needed. Predicting an *intention* from a '
                'survey is hard: an AUC of 0.79 means that, for a random pair of people where one considered '
                'emigrating and the other did not, the model gives the higher probability to the right one 79% of '
                'the time.')

# ======================================================================== SHAP
with tab_shap:
    st.markdown('SHAP splits each prediction into one contribution per answer (in log-odds). Averaging the absolute '
                'contributions over the 7,597 test people tells how much each answer moves the predictions. '
                'The 38 country columns are summed into one *country* value.')
    col_bar, col_fam = st.columns([3, 2])
    with col_bar:
        imp = importance.sort_values('pct_of_total').assign(label=lambda d: d['feature'].map(utils.LABELS))
        fig = go.Figure()
        for family_name, color in utils.FAMILY_COLORS.items():
            d = imp[imp['family'] == family_name]
            fig.add_trace(go.Bar(x=d['pct_of_total'], y=d['label'], orientation='h', name=family_name,
                                 marker_color=color, hovertemplate='%{y}: %{x:.1f}%<extra></extra>'))
        fig.update_yaxes(categoryorder='array', categoryarray=list(imp['label']))
        fig.update_layout(height=700, barmode='overlay', legend=dict(orientation='h', y=-0.1),
                          title='Importance of each answer', xaxis_title='% of the total mean |SHAP value|')
        st.plotly_chart(fig, use_container_width=True)
    with col_fam:
        fam = importance.groupby('family')['pct_of_total'].sum().sort_values(ascending=False).reset_index()
        fig = px.pie(fam, values='pct_of_total', names='family', color='family', hole=0.45,
                     color_discrete_map=utils.FAMILY_COLORS)
        fig.update_traces(texttemplate='%{percent:.0%}')
        fig.update_layout(title='By family', height=380, legend=dict(orientation='h', y=-0.15))
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('- **Personal profile** weighs most: digital use and age first.\n'
                    '- The **country** is the biggest single factor.\n'
                    '- **Views** on institutions: insecurity, low trust.\n'
                    '- **Economic hardship** weighs least on average, but see the paradox below.')

    st.markdown('#### How does one answer work?')
    features = info['features']
    c1, c2 = st.columns(2)
    f = c1.selectbox('Answer', features, index=features.index('lived_poverty'), format_func=utils.LABELS.get)
    colour = c2.selectbox('Colour by', features, index=features.index('education'), format_func=utils.LABELS.get)
    sample = shap_test.sample(3000, random_state=0)
    jitter = np.random.default_rng(0).uniform(-0.08, 0.08, len(sample)) if sample[f].nunique() < 12 else 0
    fig = px.scatter(sample.assign(x=sample[f] + jitter), x='x', y=f'shap_{f}', color=colour, opacity=0.6,
                     color_continuous_scale='RdBu_r',
                     labels={'x': utils.LABELS[f], f'shap_{f}': 'SHAP value (log-odds)', colour: utils.LABELS[colour]})
    fig.add_hline(0, line_color='black', line_width=1)
    fig.update_layout(height=430, title=f'{utils.LABELS[f]}: value of the answer vs its effect on the prediction')
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('#### The hardship paradox')
    edu = pd.cut(shap_test['education'], [-1, 1, 3, 5, 9],
                 labels=['No formal', 'Primary', 'Secondary', 'Post-secondary'])
    paradox = (shap_test.assign(education_level=edu, poverty=shap_test['lived_poverty'].round().astype(int))
               .groupby(['education_level', 'poverty'], observed=True)['shap_lived_poverty'].mean().reset_index())
    paradox['poverty'] = paradox['poverty'].map(dict(enumerate(utils.FREQUENCY)))
    fig = px.line(paradox, x='poverty', y='shap_lived_poverty', color='education_level', markers=True,
                  category_orders={'poverty': utils.FREQUENCY},
                  labels={'poverty': 'Went without basic needs (lived poverty)',
                          'shap_lived_poverty': 'mean SHAP value of lived poverty', 'education_level': 'Education'})
    fig.add_hline(0, line_color='black', line_width=1)
    fig.update_layout(height=400)
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('In the raw data, poverty looks unrelated to emigration intention. Inside the model, **more poverty '
                'always raises the prediction, by the same amount at every education level**. The poorest also have '
                'less education and connection, which lower the intention, so the two effects cancel out in the raw '
                'data. *Aspirations need both a reason to leave and the capabilities to imagine it.*')

    st.markdown('#### The country effect')
    r = country_effect[['mean_country_shap', 'pct_considered']].corr().iloc[0, 1]
    fig = px.scatter(country_effect, x='pct_considered', y='mean_country_shap', color='african_region',
                     text='iso3', hover_name='country', color_discrete_sequence=px.colors.qualitative.Set2,
                     labels={'pct_considered': '% of adults who considered emigrating',
                             'mean_country_shap': 'mean SHAP value of the country', 'african_region': 'Region'})
    fig.update_traces(textposition='top center', marker_size=10)
    fig.update_layout(height=480, title=f'Country effect vs real rate (r = {r:.2f})')
    st.plotly_chart(fig, use_container_width=True)
    st.markdown('The effect of the country (for people with the same profile) follows the real rate of each country '
                'very closely: something about the country itself (economy, migration history, diaspora, distance '
                'to Europe...) raises or lowers the intention of everybody. Our data cannot tell what it is.')

# ======================================================================== limitations
with tab_limits:
    st.markdown("""
- **Intention, not migration.** We predict whether a person has *considered* emigrating. Most of them will never leave.
- **Associations, not causes.** The model and SHAP show which answers go together with the intention, not what causes it.
- **Correlated answers share the credit.** Age, digital use, education, computer and bank account go together, so SHAP splits their effect between them: read them as a group.
- **The country is a black box.** Its effect includes everything the country stands for (economy, history, diaspora, distance...), which our data cannot separate.
- **Interviewer effect.** Part of the variation in the answers is due to the interviewer and the area, not only to the person.
- **Different moments.** Each country was interviewed at a different time between January 2024 and September 2025.
- **Weights.** Percentages in the app are weighted to represent the adult population; the model was trained without weights.
- **The app's predictions** fill the answers you do not give with the median of the survey, so they describe a "typical" person with the profile you chose.
""")
