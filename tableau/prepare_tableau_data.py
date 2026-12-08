"""Extra files for the Tableau story.

What drives emigration intentions in Africa? (Afrobarometer Round 10)
Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534) - Visual Analytics, UPF

The tableau_*.csv files of notebook 01 have one row per country. For the story we also need results for
several countries together (all countries, each African region, each education level...), which must be
computed from the individual data with the multi-country weight (`weight_all`), never by averaging country
percentages. This script creates them from data/processed/emigration_individual.csv.

Run from the project folder:  python tableau/prepare_tableau_data.py
"""
from pathlib import Path

import pandas as pd

PROCESSED = Path(__file__).resolve().parent.parent / 'data' / 'processed'
ALL = 'All countries'

data = pd.read_csv(PROCESSED / 'emigration_individual.csv')
country_info = pd.read_csv(PROCESSED / 'tableau_country.csv')[['country', 'iso3', 'african_region']]


def weighted_pct(df, by, value, weight):
    """Weighted % of value = 1 in each group of `by`."""
    g = df.assign(_w=df[weight], _wv=df[weight] * df[value]).groupby(by, observed=True)
    return g['_wv'].sum() / g['_w'].sum() * 100


# ------------------------------------------------------------------ 1. regions
levels = pd.get_dummies(data['emigration_level']).astype(int)
data_levels = pd.concat([data, levels], axis=1)
regions = pd.DataFrame({
    'pct_considered': weighted_pct(data, 'african_region', 'considered', 'weight_all'),
    'pct_a_little_bit': weighted_pct(data_levels, 'african_region', 'A little bit', 'weight_all'),
    'pct_somewhat': weighted_pct(data_levels, 'african_region', 'Somewhat', 'weight_all'),
    'pct_a_lot': weighted_pct(data_levels, 'african_region', 'A lot', 'weight_all'),
    'countries': data.groupby('african_region')['country'].nunique(),
    'respondents': data.groupby('african_region').size(),
}).round(2).reset_index()
total = pd.DataFrame([{
    'african_region': ALL,
    'pct_considered': weighted_pct(data.assign(k=ALL), 'k', 'considered', 'weight_all').iloc[0],
    'pct_a_little_bit': weighted_pct(data_levels.assign(k=ALL), 'k', 'A little bit', 'weight_all').iloc[0],
    'pct_somewhat': weighted_pct(data_levels.assign(k=ALL), 'k', 'Somewhat', 'weight_all').iloc[0],
    'pct_a_lot': weighted_pct(data_levels.assign(k=ALL), 'k', 'A lot', 'weight_all').iloc[0],
    'countries': data['country'].nunique(), 'respondents': len(data)}]).round(2)
regions = pd.concat([regions, total], ignore_index=True)
regions.to_csv(PROCESSED / 'tableau_regions.csv', index=False)

# ------------------------------------------------------------------ 2. profiles, each country + all countries
DIMENSIONS = {'age_group': 'Age group', 'education_level': 'Education', 'gender': 'Gender', 'area': 'Area',
              'employment': 'Employment'}
ORDER = {'18-24': 1, '25-34': 2, '35-44': 3, '45-54': 4, '55-64': 5, '65+': 6,
         'No formal': 1, 'Primary': 2, 'Secondary': 3, 'Post-secondary': 4, 'Man': 1, 'Woman': 2,
         'Urban': 1, 'Rural / peri-urban': 2, 'Not working, not looking': 1, 'Looking for work': 2,
         'Part time': 3, 'Full time': 4}
rows = []
for dim, label in DIMENSIONS.items():
    d = data.dropna(subset=[dim])
    per_country = pd.DataFrame({'pct_considered': weighted_pct(d, ['country', dim], 'considered', 'weight_country'),
                                'respondents': d.groupby(['country', dim]).size()}).reset_index()
    all_countries = pd.DataFrame({'pct_considered': weighted_pct(d, dim, 'considered', 'weight_all'),
                                  'respondents': d.groupby(dim).size()}).reset_index().assign(country=ALL)
    both = pd.concat([per_country, all_countries], ignore_index=True).rename(columns={dim: 'group'})
    rows.append(both.assign(dimension=label))
profiles = pd.concat(rows, ignore_index=True)
profiles = profiles.merge(country_info, on='country', how='left')
profiles.loc[profiles['country'] == ALL, 'african_region'] = ALL
profiles['group_order'] = profiles['group'].map(ORDER)
profiles['pct_considered'] = profiles['pct_considered'].round(2)
profiles = profiles[['country', 'iso3', 'african_region', 'dimension', 'group', 'group_order', 'pct_considered',
                     'respondents']]
profiles.to_csv(PROCESSED / 'tableau_profiles_all.csv', index=False)

# ------------------------------------------------------------------ 3. where and why, by group of people
AFRICA = ['Main country in own region', 'Other country in own region', 'Elsewhere in Africa']
REASON_GROUPS = {'Find work': 'Find work', 'Economic hardship': 'Hardship / poverty', 'Poverty': 'Hardship / poverty',
                 'Study': 'Study', 'Schools for children': 'Study'}


def destination_group(d):
    if d in AFRICA:
        return 'Africa'
    if d in ['Europe', 'North America']:
        return d
    return 'Other outside Africa'


movers = data[data['considered'] == 1].assign(all_people=ALL)
SCOPES = {'all_people': 'All countries', 'african_region': 'African region', 'education_level': 'Education',
          'age_group': 'Age group', 'gender': 'Gender', 'area': 'Area'}
rows = []
for question, group_of in [('destination', destination_group),
                           ('reason', lambda r: REASON_GROUPS.get(r, 'Other'))]:
    m = movers.dropna(subset=[question])
    for col, scope in SCOPES.items():
        d = m.dropna(subset=[col])
        w = d.groupby([col, question])['weight_all'].sum()
        pct = (w / w.groupby(level=0).transform('sum') * 100).rename('pct').reset_index()
        n = d.groupby(col).size().rename('respondents').reset_index()
        pct = pct.merge(n, on=col).rename(columns={col: 'group', question: 'answer'})
        rows.append(pct.assign(scope=scope, question=question, answer_group=pct['answer'].map(group_of)))
where_why = pd.concat(rows, ignore_index=True)
where_why['group_order'] = where_why['group'].map(ORDER).fillna(0).astype(int)
where_why['pct'] = where_why['pct'].round(2)
where_why = where_why[['scope', 'group', 'group_order', 'question', 'answer', 'answer_group', 'pct', 'respondents']]
where_why.to_csv(PROCESSED / 'tableau_where_why_groups.csv', index=False)

for f in ['tableau_regions.csv', 'tableau_profiles_all.csv', 'tableau_where_why_groups.csv']:
    print(f'{f:32s} {len(pd.read_csv(PROCESSED / f)):6d} rows')
