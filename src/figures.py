"""Draw the data figures from the result tables. Usage: python src/figures.py"""
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt, numpy as np, pandas as pd
BLUE, ORANGE = '#257de0', '#f47230'            # the two groups of people
GREEN, PURPLE = '#0b7a5e', '#a06cd5'           # the two ways of scoring
INK, SOFT, GRID = '#191919', '#666666', '#e3e3e3'
plt.rcParams.update({'font.family': 'Times New Roman', 'font.size': 8, 'axes.edgecolor': SOFT, 'axes.labelcolor': INK, 'text.color': INK,
                     'xtick.color': INK, 'ytick.color': INK, 'axes.spines.top': False, 'axes.spines.right': False, 'axes.linewidth': .6,
                     'xtick.major.width': .6, 'ytick.major.width': .6, 'savefig.dpi': 600, 'figure.dpi': 150})
CHECKS = ['none', 'separate pieces', 'same amount', 'same amount + activity']
NAMES = ['As recorded', 'Separate\npieces', 'Same\namount', 'Same amount\nand activity']


def save(fig, name):
    fig.savefig(f'figures/{name}.png', bbox_inches='tight', pad_inches=.03, metadata={'Software': None}); plt.close(fig)


def first_graph():
    """The one graph that a teacher shows on Day 1, large and with nothing that gives away the answer."""
    d = pd.read_csv('lesson/data/people.csv'); rng = np.random.default_rng(1); fig, ax = plt.subplots(figsize=(7, 4.5))
    for i, (g, c, m) in enumerate((('active', BLUE, 'o'), ('passive', ORANGE, 's'))):
        v = d[d.group == g].connection_all_data.to_numpy(); ax.plot(i + rng.uniform(-.1, .1, len(v)), v, m, color=c, ms=11, mew=0, alpha=.85)
        ax.hlines(v.mean(), i - .22, i + .22, color=INK, lw=2.5); ax.text(i + .26, v.mean(), f'average {v.mean():.3f}', va='center', fontsize=15)
    ax.set_xticks([0, 1], ['Active use of AI (8 people)', 'Passive use of AI (7 people)'], fontsize=15); ax.set_xlim(-.4, 1.75); ax.set_ylim(0, .35)
    ax.tick_params(axis='y', labelsize=13); ax.set_ylabel('Connection score', fontsize=15); ax.yaxis.grid(True, color=GRID, lw=.8); ax.set_axisbelow(True)
    fig.savefig('lesson/first_graph.png', dpi=200, bbox_inches='tight', metadata={'Software': None}); plt.close(fig)


def gap():
    d = pd.read_csv('lesson/data/people.csv'); rng = np.random.default_rng(1)
    panels = (('connection_all_data', '(a) What students see first', 'Connection score', (0, .35)), ('minutes_recorded', '(b) What they find next', 'Minutes recorded', (0, 60)),
              ('connection_equal_pieces', '(c) Same amount for everyone', 'Connection score', (0, .35)))
    fig, axes = plt.subplots(1, 3, figsize=(7, 1.75), gridspec_kw={'wspace': .38})
    for ax, (col, title, ylab, lim) in zip(axes, panels):
        for i, (g, c, m) in enumerate((('active', BLUE, 'o'), ('passive', ORANGE, 's'))):
            v = d[d.group == g][col].to_numpy(); mid = np.median(v) if col == 'minutes_recorded' else v.mean()
            ax.plot(i + rng.uniform(-.13, .13, len(v)), v, m, color=c, ms=4.5, mew=0, alpha=.85); ax.hlines(mid, i - .25, i + .25, color=INK, lw=1.3)
            ax.text(i + .29, mid, f'{mid:.1f}' if col == 'minutes_recorded' else f'{mid:.3f}', va='center', fontsize=7.5)
        ax.set_xticks([0, 1], ['Active (8)', 'Passive (7)']); ax.set_xlim(-.5, 1.7); ax.set_ylim(*lim); ax.set_ylabel(ylab); ax.set_title(title, fontsize=9, pad=5)
        if col == 'connection_equal_pieces': ax.axhline(1.13 / np.sqrt(d.pieces_used.min()), color=SOFT, lw=1, ls='--', zorder=1)    # expected with no connection
        ax.yaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True)
    save(fig, 'fig_gap')


def length():
    d = pd.read_csv('results/length_curve.csv'); p = d.groupby(['group', 'sub', 'minutes'])[['wpli', 'pieces']].mean().reset_index()
    fig, ax = plt.subplots(figsize=(3.4, 1.85))
    for g, c, m, name in (('active', BLUE, 'o', 'Active group (long recordings)'), ('passive', ORANGE, 's', 'Passive group (short recordings)')):
        q = p[p.group == g].groupby('minutes').agg(v=('wpli', 'mean'), n=('sub', 'nunique')); q = q[q.n >= 6]
        ax.plot(q.index, q.v, color=c, marker=m, ms=5, lw=1.6, mec='white', mew=.6, label=name, zorder=3 if g == 'passive' else 2)
    n = d.groupby('minutes').pieces.median(); ax.plot(n.index, 1.13 / np.sqrt(n), color=SOFT, lw=1, ls='--', label='No connection at all (expected)')
    ax.set_xscale('log', base=2); ax.set_xticks(n.index, [f'{x:g}' for x in n.index]); ax.minorticks_off(); ax.set_ylim(0, .5)
    ax.set_xlabel('Minutes of clean recording used'); ax.set_ylabel('Connection score (13–30 Hz)')
    ax.yaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True); ax.legend(frameon=False, loc='upper right', fontsize=7.5, handlelength=2.2); save(fig, 'fig_length')


def alarms():
    """Two scores, four versions of the comparison. Same colors for the scores as in limits()."""
    d = pd.read_csv('results/study_a_rates.csv'); d = d[(d.kind == 'false alarm') & (d.statistic == 'mean rate')]
    fig, axes = plt.subplots(1, 2, figsize=(7, 1.6), sharey=True, gridspec_kw={'wspace': .07})
    for ax, s, title in zip(axes, ('same activity', 'different activity'), ('(a) Both groups did the same kind of activity', '(b) The groups did different activities')):
        for m, c, dx, name in (('lesson score', GREEN, -.19, "The lesson's score"), ('all 24', PURPLE, .19, 'Average of all 24 analyses')):
            q = d[(d.measures == m) & (d.situation == s)].set_index('level').loc[CHECKS]; x = np.arange(4) + dx; y = q.rate.to_numpy() * 100
            ax.bar(x, y, .36, color=c, label=name, zorder=2)
            ax.errorbar(x, y, [y - q.lo * 100, q.hi * 100 - y], fmt='none', ecolor=INK, elinewidth=.8, capsize=2, zorder=3)
            for xi, yi, hi in zip(x, y, q.hi * 100): ax.text(xi, hi + 2, f'{int(yi + .5 + 1e-9)}%', ha='center', va='bottom', fontsize=8)
        ax.axhline(5, color=INK, lw=.8, ls='--', zorder=4); ax.set_title(title, fontsize=9, pad=5); ax.set_xticks(range(4), NAMES, fontsize=8); ax.tick_params(axis='x', length=0)
        ax.set_ylim(0, 112); ax.set_yticks([0, 25, 50, 75, 100]); ax.yaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True)
    axes[0].set_ylabel('False alarms (%)'); axes[1].legend(facecolor='white', edgecolor='none', framealpha=1, loc='center right', bbox_to_anchor=(1.01, .62), fontsize=7.5, handlelength=1.1, handletextpad=.5, borderpad=.1); save(fig, 'fig_alarms')


def limits():
    d = pd.read_csv('results/study_c.csv'); fig, (a, b) = plt.subplots(1, 2, figsize=(7, 1.56), gridspec_kw={"wspace": .2, 'width_ratios': [1.25, 1]})
    for m, c, k, name in (('lesson score', GREEN, 'o', "The lesson's score"), ('all 24', PURPLE, 's', 'Average of all 24 analyses'), ('dwpli', SOFT, '^', 'Corrected wPLI')):
        q = d[(d.measures == m) & (d.group_1 == 8)].sort_values('ratio'); a.fill_between(q.ratio, q.lo * 100, q.hi * 100, color=c, alpha=.15, lw=0)
        a.plot(q.ratio, q.rate * 100, color=c, marker=k, ms=4.5, lw=1.5, mec='white', mew=.5, label=name)
    a.set_xscale('log'); a.minorticks_off(); t = [1, 1.1, 1.25, 1.5, 2, 3, 5, 10]; a.set_xticks(t, [f'{x:g}' if x != 1.1 else '' for x in t]); a.set_xlabel('Times as much data in group 1 as in group 2'); a.set_ylabel('False alarms (%)')
    a.set_title('(a) How unequal is too unequal?', fontsize=9, pad=5); a.legend(facecolor='white', edgecolor='none', framealpha=1, loc='center right', bbox_to_anchor=(1, .59), fontsize=8, handlelength=2.6)
    for q, face, ls, name in ((2, GREEN, '-', 'Twice as much data in one group'), (1, 'white', '--', 'Same amount of data')):    # same score as in (a), so the same color
        t = d[(d.measures == 'lesson score') & (d.ratio == q)].sort_values('group_1'); b.fill_between(range(4), t.lo * 100, t.hi * 100, color=GREEN, alpha=.15, lw=0)
        b.plot(range(4), t.rate * 100, color=GREEN, marker='o', ms=4.5, lw=1.5, ls=ls, mfc=face, mec='white' if q == 2 else GREEN, mew=.5 if q == 2 else 1, label=name)
    b.set_xticks(range(4), ['5 and 5', '8 and 7', '12 and 12', '20 and 20']); b.set_xlabel('People in each group'); b.set_title("(b) Do more people help? (the lesson's score)", fontsize=9, pad=5); b.legend(facecolor='white', edgecolor='none', framealpha=1, loc='center right', bbox_to_anchor=(1, .37), fontsize=8, handlelength=2.6)
    for ax in (a, b):
        ax.set_ylim(0, 104); ax.set_yticks([0, 25, 50, 75, 100]); ax.axhline(5, color=INK, lw=.7, ls=':', zorder=1); ax.yaxis.grid(True, color=GRID, lw=.5); ax.set_axisbelow(True)
    save(fig, 'fig_limits')


if __name__ == '__main__':
    first_graph(); gap(); length(); alarms(); limits()
