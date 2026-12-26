"""Study A, step 2: false-alarm and missed-effect rates over 1,000 random fake groupings.
Usage: python src/study_a_rates.py study_a.npz results/study_a"""
import csv, sys
import numpy as np
import core

SEED, DRAWS, ALPHA = 20270110, 1000, 0.05
# level -> (condition for the long group, condition for the short group)
LEVELS = {
    'different activity': {'none': ('session_ov', 'open_ov'), 'separate pieces': ('session_sep', 'open_sep'),
                           'same amount': ('session_same', 'open_sep'),
                           'same amount + activity': ('open_sep', 'open_sep')},
    'same activity': {'none': ('tasks_ov', 'one_ov'), 'separate pieces': ('tasks_sep', 'one_sep'),
                      'same amount': ('tasks_same', 'one_sep'),
                      'same amount + activity': ('one_sep', 'one_sep')},
}


def draw(people, seed=SEED):
    r = np.random.default_rng(seed)
    return np.array([r.choice(people, 15, replace=False) for _ in range(DRAWS)])


def tests(A, B, D):
    """A, B: people x 24. Returns p and mean difference (first group minus second), draws x 24."""
    P, M = np.empty((len(D), A.shape[1])), np.empty((len(D), A.shape[1]))
    for g in range(A.shape[1]):
        P[:, g], M[:, g] = core.perm_p(np.hstack([A[D[:, :8], g], B[D[:, 8:], g]]))
    return P, M


def main(npz, out_prefix):
    z = np.load(npz, allow_pickle=False); X = z['X']; conds = list(z['conds']); grid = list(z['grid'])
    n = X.shape[0]                                            # people x strength x condition x analysis
    c = {k: i for i, k in enumerate(conds)}
    groups = np.array_split(np.random.default_rng(SEED + 1).permutation(n), 10)
    pools = [np.arange(n)] + [np.setdiff1d(np.arange(n), g) for g in groups]
    draws = [draw(p) for p in pools]
    meas = np.array([g.split('|')[0] for g in grid]); subsets = {'all 24': np.ones(24, bool)}
    subsets.update({m: meas == m for m in core.MEASURES}); subsets['lesson score'] = np.array([g == 'wpli|beta|4' for g in grid])
    rows, cell = [], []

    def report(kind, situation, level, planted, strength, hit):
        """hit: function draws-array -> boolean draws x 24; adds the rate and jackknife interval."""
        H = [hit(D) for D in draws]
        for name, s in subsets.items():
            for stat, f in (('mean rate', lambda h: h[:, s].mean()), ('any', lambda h: h[:, s].any(1).mean())):
                v = np.array([f(h) for h in H]); j = v[1:]
                se = np.sqrt(9 / 10 * ((j - j.mean()) ** 2).sum())
                rows.append(dict(kind=kind, situation=situation, level=level, planted_in=planted, strength=strength,
                                 measures=name, statistic=stat, rate=round(v[0], 4),
                                 lo=round(max(0, v[0] - 1.96 * se), 4), hi=round(min(1, v[0] + 1.96 * se), 4)))
        for g, r in zip(grid, H[0].mean(0)):
            cell.append(dict(kind=kind, situation=situation, level=level, planted_in=planted, strength=strength,
                             analysis=g, rate=round(r, 4)))

    for sit, levels in LEVELS.items():
        for lev, (a, b) in levels.items():
            A, B = X[:, 0, c[a]], X[:, 0, c[b]]
            report('false alarm', sit, lev, '', 0, lambda D: tests(A, B, D)[0] < ALPHA)
            _, M = tests(A, B, draws[0])
            for g, r in zip(grid, (M > 0).mean(0)):
                cell.append(dict(kind='share long > short', situation=sit, level=lev, planted_in='', strength=0,
                                 analysis=g, rate=round(r, 4)))
            for who in ('long', 'short'):
                for ki, k in enumerate(z['strengths']):
                    if k == 0:
                        continue
                    A1 = X[:, ki, c[a]] if who == 'long' else A
                    B1 = X[:, ki, c[b]] if who == 'short' else B
                    sign = 1 if who == 'long' else -1

                    def hit(D):
                        p, m = tests(A1, B1, D)
                        return (p < ALPHA) & (m * sign > 0)
                    report('effect found', sit, lev, who, float(k), hit)
    A, B = X[:, 0, c['ec_sep']], X[:, 0, c['eo_sep']]
    report('eyes closed vs open found (closed higher)', 'rest', 'no overlap', '', 0,
           lambda D: (lambda r: (r[0] < ALPHA) & (r[1] > 0))(tests(A, B, D)))
    for name, R in (('rates', rows), ('cells', cell)):
        with open(f'{out_prefix}_{name}.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, R[0]); w.writeheader(); w.writerows(R)
    for r in rows:
        if r['measures'] == 'all 24' and r['kind'] == 'false alarm':
            print(f"{r['situation']:20s} {r['level']:24s} {r['statistic']:10s} {r['rate']:.3f} [{r['lo']:.3f}, {r['hi']:.3f}]")


if __name__ == '__main__':
    main(*sys.argv[1:3])
