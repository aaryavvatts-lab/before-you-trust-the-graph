"""Draw the data figures from the result tables. Usage: python src/figures.py"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd
BLUE, ORANGE, INK, SOFT, GRID = '#257de0', '#f47230', '#191919', '#666666', '#e3e3e3'
plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 8, 'axes.edgecolor': SOFT, 'axes.labelcolor': INK, 'text.color': INK,
                     'xtick.color': INK, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .6,
                     'xtick.major.width': .6, 'ytick.major.width': .6, 'savefig.dpi': 600, 'figure.dpi': 150})
CHECKS = ['none', 'separate pieces', 'same amount', 'same amount + activity']
NAMES = ['No check', 'Separate pieces', 'Same amount', 'Same amount\n+ activity']


def save(fig, name):
    fig.savefig(f'figures/{name}.png', bbox_inches='tight', pad_inches=.03, metadata={'Software': None}); plt.close(fig)


def gap():
    d = pd.read_csv('lesson/data/people.csv'); rng = np.random.default_rng(1)
    panels = (('connection_all_data', '(a) What students see first', 'Connection score', (0, .3)), ('minutes_recorded', '(b) What they find next', 'Minutes recorded', (0, 60)),
              ('connection_equal_pieces', '(c) About the same amount', 'Connection score', (0, .3)))
    fig, axes = plt.subplots(1, 3, figsize=(7, 1.85), gridspec_kw={'wspace': .38})
    for ax, (col, title, ylab, lim) in zip(axes, panels):
        for i, (g, c, m) in enumerate((('active', BLUE, 'o'), ('passive', ORANGE, 's'))):
            v = d[d.group == g][col].to_numpy(); mid = np.median(v) if col == 'minutes_recorded' else v.mean()
            ax.plot(i + rng.uniform(-.13, .13, len(v)), v, m, color=c, ms=4.5, mew=0, alpha=.85); ax.hlines(mid, i - .25, i + .25, color=INK, lw=1.3)
            ax.text(i + .29, mid, f'{mid:.1f}' if col == 'minutes_recorded' else f'{mid:.3f}', va='center', fontsize=7.5)
        ax.set_xticks([0, 1], ['Active (8)', 'Passive (7)']); ax.set_xlim(-.5, 1.7); ax.set_ylim(*lim); ax.set_ylabel(ylab); ax.set_title(title, fontsize=8.5, pad=5)
        ax.yaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True)
    save(fig, 'fig_gap')


def length():
    d = pd.read_csv('results/length_curve.csv'); p = d.groupby(['group', 'sub', 'minutes'])[['wpli', 'pieces']].mean().reset_index()
    fig, ax = plt.subplots(figsize=(3.4, 2.1))
    for g, c, m, name in (('active', BLUE, 'o', 'Active group (long recordings)'), ('passive', ORANGE, 's', 'Passive group (short recordings)')):
        q = p[p.group == g].groupby('minutes').agg(v=('wpli', 'mean'), n=('sub', 'nunique')); q = q[q.n >= 6]
        ax.plot(q.index, q.v, color=c, marker=m, ms=5, lw=1.6, mec='white', mew=.6, label=name, zorder=3 if g == 'passive' else 2)
    n = d.groupby('minutes').pieces.median(); ax.plot(n.index, 1.13 / np.sqrt(n), color=SOFT, lw=1, ls='--', label='No connection at all (rule of thumb)')
    ax.set_xscale('log', base=2); ax.set_xticks(n.index, [f'{x:g}' for x in n.index]); ax.minorticks_off(); ax.set_ylim(0, .5)
    ax.set_xlabel('Minutes of clean recording used'); ax.set_ylabel('Connection score (13–30 Hz)')
    ax.yaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True); ax.legend(frameon=False, loc='upper right', fontsize=7.5, handlelength=2.2); save(fig, 'fig_length')


def alarms():
    d = pd.read_csv('results/study_a_rates.csv'); d = d[(d.kind == 'false alarm') & (d.statistic == 'mean rate')]
    fig, axes = plt.subplots(1, 5, figsize=(7, 1.85), sharey=True, sharex=True, gridspec_kw={'wspace': .1})
    for ax, (m, name) in zip(axes, (('wpli', "wPLI (lesson's type)"), ('coherence', 'Coherence'), ('dwpli', 'Corrected wPLI'), ('power', 'Power'), ('all 24', 'Average of all 24'))):
        for s, c, k, dy in (('same activity', BLUE, 'o', -.19), ('different activity', ORANGE, 's', .19)):
            q = d[(d.measures == m) & (d.situation == s)].set_index('level').loc[CHECKS]; y = np.arange(4) + dy
            ax.hlines(y, q.lo * 100, q.hi * 100, color=c, lw=1.2); ax.plot(q.rate * 100, y, k, color=c, ms=4, mew=0, label='Same activity' if s == 'same activity' else 'Different activity (matched in the last row)')
            for yi, rate, hi in zip(y, q.rate * 100, q.hi * 100): ax.text(hi + 2.5, yi, f'{rate:.0f}%', va='center', fontsize=6.8, bbox=dict(fc='white', ec='none', pad=.4))
        ax.axvline(5, color=SOFT, lw=.8, ls='--', zorder=0); ax.set_title(name, fontsize=8.5, pad=4); ax.set_xlim(0, 106); ax.set_xticks([5, 25, 50, 75])
        for x in (25, 50, 75): ax.axvline(x, color=GRID, lw=.5, zorder=0)
        ax.tick_params(axis='y', length=0)
    axes[0].set_yticks(range(4), NAMES); axes[0].invert_yaxis(); fig.supxlabel('False alarms (% of random group pairs with p < 0.05, averaged over the 6 analyses of each measure)', fontsize=8, y=-.08)
    fig.legend(*axes[0].get_legend_handles_labels(), frameon=False, ncol=2, loc='upper center', bbox_to_anchor=(.5, 1.1)); save(fig, 'fig_alarms')


def limits():
    d = pd.read_csv('results/study_c.csv'); fig, (a, b) = plt.subplots(1, 2, figsize=(7, 1.78), gridspec_kw={"wspace": .22, 'width_ratios': [1.25, 1]})
    for m, c, k, name in (('lesson score', BLUE, 'o', "The lesson's score"), ('all 24', ORANGE, 's', 'Average of 24 analyses'), ('dwpli', SOFT, '^', 'Corrected wPLI')):
        q = d[(d.measures == m) & (d.group_1 == 8)].sort_values('ratio'); a.fill_between(q.ratio, q.lo * 100, q.hi * 100, color=c, alpha=.13, lw=0)
        a.plot(q.ratio, q.rate * 100, color=c, marker=k, ms=4.5, lw=1.5, mec='white', mew=.5, label=name)
    a.set_xscale('log'); a.minorticks_off(); a.set_xticks([1, 1.25, 1.5, 2, 3, 5, 10], ['1', '1.25', '1.5', '2', '3', '5', '10']); a.set_xlabel('Times as much data in group 1 as in group 2'); a.set_ylabel('False alarms (%)')
    a.set_title('(a) How unequal is too unequal?', fontsize=8.5, pad=5); a.legend(frameon=False, loc='center right', bbox_to_anchor=(1, .52), fontsize=7.5)
    for q, face, ls, name in ((2, BLUE, '-', 'Twice as much data in one group'), (1, 'white', '--', 'Equal data')):    # same score as in (a), so the same color
        t = d[(d.measures == 'lesson score') & (d.ratio == q)].sort_values('group_1'); b.fill_between(range(4), t.lo * 100, t.hi * 100, color=BLUE, alpha=.13, lw=0)
        b.plot(range(4), t.rate * 100, color=BLUE, marker='o', ms=4.5, lw=1.5, ls=ls, mfc=face, mec='white' if q == 2 else BLUE, mew=.5 if q == 2 else 1, label=name)
    b.set_xticks(range(4), ['5 and 5', '8 and 7', '12 and 12', '20 and 20']); b.set_xlabel('People in each group'); b.set_title("(b) Do more people help? (lesson's score)", fontsize=8.5, pad=5); b.legend(frameon=False, loc='center right', bbox_to_anchor=(1, .42), fontsize=7.5)
    for ax in (a, b):
        ax.set_ylim(0, 104); ax.set_yticks([5, 25, 50, 75, 100]); ax.yaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True)
    save(fig, 'fig_limits')


def real():
    t = pd.read_csv('results/study_b_tests.csv'); n = t[t.p < .05].groupby('test').size()
    rows = [('All data, as recorded', 'groups: none'), ('Separate pieces', 'groups: separate pieces'), ('Same amount of data', 'groups: same amount'), ('Before any AI use', 'groups: before-AI baseline')]
    v = [int(n.get(k, 0)) for _, k in rows]
    fig, ax = plt.subplots(figsize=(3.4, 1.5)); ax.barh(range(4), v, color=BLUE, height=.55)
    for i, x in enumerate(v): ax.text(x + .3, i, f'{x} of 24', va='center')
    ax.set_yticks(range(4), [r[0] for r in rows]); ax.invert_yaxis(); ax.set_xlim(0, 24); ax.set_xticks([0, 6, 12, 18, 24]); ax.tick_params(axis='y', length=0)
    ax.set_xlabel('Analyses reporting a group difference (p < 0.05)'); ax.xaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True); save(fig, 'fig_real')


if __name__ == '__main__':
    gap(); length(); alarms(); limits(); real()
