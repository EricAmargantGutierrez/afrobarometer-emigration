"""Make the figures of the report (SVG, text kept as text so it uses the report's font).

What drives emigration intentions in Africa? (Afrobarometer Round 10)
Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534) - Visual Analytics, UPF

Run from the project root:  python report/make_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'processed'
OUT = ROOT / 'report' / 'figures'
OUT.mkdir(exist_ok=True)

INK, MUTED, GRID, BAR = '#191919', '#666666', '#e6e6e6', '#257de0'
plt.rcParams.update({
    'svg.fonttype': 'none', 'font.family': 'sans-serif', 'font.sans-serif': ['Segoe UI', 'Arial'],
    'font.size': 7.5, 'text.color': INK, 'axes.labelcolor': MUTED, 'axes.edgecolor': '#bbbbbb',
    'xtick.color': MUTED, 'ytick.color': MUTED, 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.titlesize': 8, 'axes.titleweight': 'bold', 'axes.titlelocation': 'left',
})
REGIONS = ['West Africa', 'Central Africa', 'Southern Africa', 'North Africa', 'East Africa']
SHORT = {"Côte d'Ivoire": "Côte d'Ivoire", 'Gambia, The': 'Gambia', 'Congo-Brazzaville': 'Congo-Brazz.',
         'São Tomé and Príncipe': 'São Tomé & P.', 'Guinea-Bissau': 'Guinea-Bissau'}


def save(fig, name):
    fig.savefig(OUT / f'{name}.svg', bbox_inches='tight', pad_inches=0.02)
    plt.close(fig)
    print('saved', name)


def countries():
    c = pd.read_csv(DATA / 'tableau_country.csv')
    r = pd.read_csv(DATA / 'tableau_regions.csv').set_index('african_region')
    fig, ax = plt.subplots(figsize=(7.2, 2.25))
    x, ticks, labels = 0, [], []
    for region in REGIONS:
        sub = c[c.african_region == region].sort_values('pct_considered', ascending=False)
        xs = list(range(x, x + len(sub)))
        ax.bar(xs, sub.pct_considered, width=0.78, color=BAR, edgecolor='white', linewidth=0.4)
        mean = r.loc[region, 'pct_considered']
        ax.hlines(mean, xs[0] - 0.45, xs[-1] + 0.45, color=INK, linewidth=1)
        ax.text((xs[0] + xs[-1]) / 2, 86, f'{region}\n{mean:.0f}%', ha='center', va='top', fontsize=7.5,
                color=INK, linespacing=1.2)
        ticks += xs
        labels += [SHORT.get(n, n) for n in sub.country]
        x += len(sub) + 1
    ax.set_xticks(ticks, labels, rotation=90, fontsize=6.3)
    ax.tick_params(axis='x', length=0, pad=2)
    ax.set_xlim(-0.8, x - 1.2)
    ax.set_ylim(0, 88)
    ax.set_yticks([0, 20, 40, 60, 80], ['0', '20', '40', '60', '80%'])
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_ylabel('Have considered emigrating')
    save(fig, 'fig1_countries')


def importance(ax):
    s = pd.read_csv(DATA / 'shap_importance.csv').head(10).iloc[::-1]
    labels = {'country': 'Country (38 columns summed)', 'digital_use': 'Digital use', 'age': 'Age',
              'looking_for_work': 'Looking for work', 'female': 'Woman', 'feels_unsafe': 'Feels unsafe',
              'trust_institutions': 'Trust in institutions', 'lived_poverty': 'Lived poverty',
              'education': 'Education', 'social_trust': 'Social trust', 'computer': 'Uses a computer',
              'farmer': 'Farmer', 'corruption': 'Perceived corruption'}
    arrow = {True: '↑', False: '↓'}
    ax.barh(range(len(s)), s.pct_of_total, height=0.7, color=BAR)
    for i, (_, row) in enumerate(s.iterrows()):
        tag = '' if row.feature == 'country' else f'  {arrow[row.direction > 0]}'
        ax.text(row.pct_of_total + 0.3, i, f'{row.pct_of_total:.1f}%{tag}', va='center', fontsize=7, color=INK)
    ax.set_yticks(range(len(s)), [labels.get(f, f) for f in s.feature], fontsize=7)
    ax.tick_params(axis='y', length=0)
    ax.set_xlim(0, 25)
    ax.set_xticks([0, 5, 10, 15, 20, 25], ['0', '5', '10', '15', '20', '25%'])
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines['left'].set_visible(False)
    ax.set_xlabel('Share of total mean |SHAP| (test set)')
    ax.set_title('a. Top 10 features in the model (SHAP)')


def paradox(ax):
    d = pd.read_csv(DATA / 'emigration_individual.csv',
                    usecols=['lived_poverty', 'education_level', 'considered', 'weight_all'])
    d = d.dropna()
    d['pov'] = d.lived_poverty.round().astype(int)
    d['w'] = d.considered * d.weight_all
    g = d.groupby(['education_level', 'pov'])[['w', 'weight_all']].sum()
    pct = (g.w / g.weight_all * 100).unstack(0)
    levels = [('No formal', '#9ecae1'), ('Primary', '#4a98c9'), ('Secondary', '#1764ab'),
              ('Post-secondary', '#08306b')]
    for name, col in levels:
        ax.plot(pct.index, pct[name], color=col, linewidth=2, marker='o', markersize=3.5,
                markeredgecolor='white', markeredgewidth=0.6, label=name)
    ax.legend(title='Education', loc='lower right', ncol=2, fontsize=6.8, title_fontsize=6.8, frameon=False,
              handlelength=1.6, columnspacing=1)
    ax.set_xticks(range(5), ['Never', 'Once or\ntwice', 'Several\ntimes', 'Many\ntimes', 'Always'], fontsize=6.8)
    ax.set_xlabel('Went without basic needs in the past year (lived poverty)')
    ax.set_xlim(-0.2, 4.2)
    ax.set_ylim(10, 70)
    ax.set_yticks([10, 20, 30, 40, 50, 60, 70], ['10', '20', '30', '40', '50', '60', '70%'])
    ax.yaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.set_ylabel('Have considered emigrating')
    ax.set_title('b. Intention by lived poverty and education')


def model_figure():
    fig, (a, b) = plt.subplots(1, 2, figsize=(7.2, 2.5), gridspec_kw={'width_ratios': [1, 1], 'wspace': 0.32})
    importance(a)
    paradox(b)
    save(fig, 'fig2_model')


if __name__ == '__main__':
    countries()
    model_figure()
