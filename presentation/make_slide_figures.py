"""Make the chart images of the presentation (PNG, sized for 1920x1080 slides).

What drives emigration intentions in Africa? (Afrobarometer Round 10)
Eric Amargant (NIA 284566), Oriol Carreras (NIA 285534) - Visual Analytics, UPF

Run from the project root:  python presentation/make_slide_figures.py
"""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data' / 'processed'
OUT = ROOT / 'presentation' / 'figures'
OUT.mkdir(exist_ok=True)

INK, MUTED, GRID, BAR, SURFACE = '#14213D', '#4A5568', '#E4E4DE', '#257de0', '#FBFBF8'
plt.rcParams.update({
    'font.family': 'sans-serif', 'font.sans-serif': ['Segoe UI', 'Arial'], 'font.size': 15,
    'text.color': INK, 'axes.labelcolor': MUTED, 'axes.edgecolor': '#B8B8B0', 'xtick.color': MUTED,
    'ytick.color': MUTED, 'axes.spines.top': False, 'axes.spines.right': False,
    'figure.facecolor': SURFACE, 'axes.facecolor': SURFACE, 'savefig.facecolor': SURFACE,
})
REGIONS = ['West Africa', 'Central Africa', 'Southern Africa', 'North Africa', 'East Africa']
SHORT = {'Gambia, The': 'Gambia', 'Congo-Brazzaville': 'Congo-Brazz.', 'São Tomé and Príncipe': 'São Tomé & P.'}


def save(fig, name):
    fig.savefig(OUT / f'{name}.png', dpi=150, bbox_inches='tight', pad_inches=0.08)
    plt.close(fig)
    print('saved', name)


def grid_y(ax):
    ax.yaxis.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)


def countries():
    c = pd.read_csv(DATA / 'tableau_country.csv')
    r = pd.read_csv(DATA / 'tableau_regions.csv').set_index('african_region')
    fig, ax = plt.subplots(figsize=(13.6, 4.9))
    x, ticks, labels = 0, [], []
    for region in REGIONS:
        sub = c[c.african_region == region].sort_values('pct_considered', ascending=False)
        xs = list(range(x, x + len(sub)))
        ax.bar(xs, sub.pct_considered, width=0.78, color=BAR, edgecolor=SURFACE, linewidth=1)
        mean = r.loc[region, 'pct_considered']
        ax.hlines(mean, xs[0] - 0.45, xs[-1] + 0.45, color=INK, linewidth=2.2)
        ax.text((xs[0] + xs[-1]) / 2, 92, region, ha='center', va='top', fontsize=15, color=INK, fontweight='bold')
        ax.text((xs[0] + xs[-1]) / 2, 85, f'{mean:.0f}%', ha='center', va='top', fontsize=15, color=INK)
        ticks += xs
        labels += [SHORT.get(n, n) for n in sub.country]
        x += len(sub) + 1
    ax.set_xticks(ticks, labels, rotation=90, fontsize=12.5)
    ax.tick_params(axis='x', length=0, pad=3)
    ax.set_xlim(-0.8, x - 1.2)
    ax.set_ylim(0, 93)
    ax.set_yticks([0, 20, 40, 60, 80], ['0', '20', '40', '60', '80%'])
    grid_y(ax)
    ax.set_ylabel('Have considered emigrating')
    save(fig, 'countries')


FAMILY_COLOURS = {'Personal profile': '#257de0', 'Country': '#14213D',
                  'Views on country and institutions': '#f47230', 'Economic hardship': '#00b894'}
FEATURE_LABELS = {
    'country': 'Country', 'digital_use': 'Digital use', 'age': 'Age', 'looking_for_work': 'Looking for work',
    'female': 'Woman', 'feels_unsafe': 'Feels unsafe', 'trust_institutions': 'Trust in institutions',
    'lived_poverty': 'Lived poverty', 'education': 'Education', 'social_trust': 'Social trust',
    'computer': 'Uses a computer', 'farmer': 'Farmer', 'corruption': 'Perceived corruption',
    'government_performance': 'Government performance', 'works_part_time': 'Works part time',
    'urban': 'Urban area', 'student': 'Student', 'mobile_money': 'Mobile money', 'free_speech': 'Free speech',
    'country_right_direction': 'Country going the right way', 'democracy_satisfaction': 'Democracy satisfaction',
    'living_conditions': 'Living conditions', 'living_vs_last_year': 'Living vs last year',
    'works_full_time': 'Works full time', 'homemaker': 'Homemaker', 'bank_account': 'Bank account',
    'country_economy': 'Country economy'}


def importance():
    """All 27 features in two columns (ranks 1-14 and 15-27) on one shared scale, coloured by family."""
    s = pd.read_csv(DATA / 'shap_importance.csv').reset_index(drop=True)
    halves = [s.iloc[:14], s.iloc[14:]]
    fig, axes = plt.subplots(1, 2, figsize=(13.9, 4.25), sharex=True, gridspec_kw={'wspace': 0.62})
    for ax, part in zip(axes, halves):
        part = part.iloc[::-1]
        y = range(len(part))
        ax.barh(y, part.pct_of_total, height=0.66, color=[FAMILY_COLOURS[f] for f in part.family])
        for i, (_, row) in enumerate(part.iterrows()):
            tag = '' if row.feature == 'country' else (' ↑' if row.direction > 0 else ' ↓')
            ax.text(row.pct_of_total + 0.3, i, f'{row.pct_of_total:.1f}%{tag}', va='center', fontsize=14.5, color=INK)
        ax.set_yticks(list(y), [f'{r}. {FEATURE_LABELS.get(f, f)}' for r, f in zip(part.index + 1, part.feature)],
                      fontsize=14.5, color=INK)
        ax.set_ylim(len(part) - 14.6, len(part) - 0.4)
        ax.tick_params(axis='y', pad=4)
        ax.tick_params(axis='y', length=0)
        ax.spines['left'].set_visible(False)
        ax.xaxis.grid(True, color=GRID, linewidth=1)
        ax.set_axisbelow(True)
        ax.set_xlim(0, 24)
        ax.set_xticks([0, 5, 10, 15, 20], ['0', '5', '10', '15', '20%'])
    save(fig, 'importance')


def paradox():
    d = pd.read_csv(DATA / 'emigration_individual.csv',
                    usecols=['lived_poverty', 'education_level', 'considered', 'weight_all']).dropna()
    d['pov'] = d.lived_poverty.round().astype(int)
    d['w'] = d.considered * d.weight_all
    g = d.groupby(['education_level', 'pov'])[['w', 'weight_all']].sum()
    pct = (g.w / g.weight_all * 100).unstack(0)
    allp = d.groupby('pov')[['w', 'weight_all']].sum()
    allp = allp.w / allp.weight_all * 100
    levels = [('No formal', '#9ecae1'), ('Primary', '#4a98c9'), ('Secondary', '#1764ab'),
              ('Post-secondary', '#08306b')]
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    ax.plot(allp.index, allp, color='#f47230', linewidth=3, linestyle=(0, (4, 2)), label='Everybody')
    for name, col in levels:
        ax.plot(pct.index, pct[name], color=col, linewidth=3, marker='o', markersize=7,
                markeredgecolor=SURFACE, markeredgewidth=1.2, label=name)
    ax.legend(loc='lower right', ncol=2, fontsize=13.5, frameon=False, handlelength=2, columnspacing=1.2)
    ax.set_xticks(range(5), ['Never', 'Once or\ntwice', 'Several\ntimes', 'Many\ntimes', 'Always'])
    ax.set_xlabel('Went without basic needs in the past year')
    ax.set_xlim(-0.2, 4.2)
    ax.set_ylim(5, 70)
    ax.set_yticks([10, 20, 30, 40, 50, 60, 70], ['10', '20', '30', '40', '50', '60', '70%'])
    grid_y(ax)
    ax.set_ylabel('Have considered emigrating')
    save(fig, 'paradox')


def country_effect():
    s = pd.read_csv(DATA / 'shap_country_effect.csv')
    fig, ax = plt.subplots(figsize=(7.4, 5.6))
    ax.scatter(s.pct_considered, s.mean_country_shap, s=70, color=BAR, edgecolor=SURFACE, linewidth=1.2, zorder=3)
    ax.axhline(0, color='#B8B8B0', linewidth=1.2)
    offsets = {'Liberia': (-10, 0), 'Guinea-Bissau': (-10, 0), 'Tanzania': (10, -4),
               'South Africa': (10, 0), 'Nigeria': (10, -10)}
    for name, (dx, dy) in offsets.items():
        row = s[s.country == name].iloc[0]
        ax.annotate(name, (row.pct_considered, row.mean_country_shap), fontsize=13.5, color=INK,
                    xytext=(dx, dy), textcoords='offset points', va='center', ha='right' if dx < 0 else 'left')
    ax.set_xlabel('Have considered emigrating (real rate)')
    ax.set_ylabel('Country effect in the model (log-odds)')
    ax.set_xticks([0, 20, 40, 60, 80], ['0', '20', '40', '60', '80%'])
    ax.set_xlim(0, 85)
    ax.grid(True, color=GRID, linewidth=1)
    ax.set_axisbelow(True)
    save(fig, 'country_effect')


if __name__ == '__main__':
    countries()
    importance()
    paradox()
    country_effect()
