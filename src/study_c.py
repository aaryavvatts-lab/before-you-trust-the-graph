"""Study C (added after Studies A and B; see protocol change 6): how unequal is too unequal, and do more people help?
Usage: python src/study_c.py <EEGMMIDB files folder> <study_a npz> results/study_c.csv"""
import csv, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, mne
import core
from study_a_features import SEED, TASK, load
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')

RATIOS = [1, 1.1, 1.25, 1.5, 2, 3, 5, 10]
BASE = {2: 60, 4: 30}                                          # two minutes of data
SIZES = [(8, 7, RATIOS), (5, 5, [1, 2, 10]), (12, 12, [1, 2, 10]), (20, 20, [1, 2, 10])]
REPEATS, DRAWS, SPLITS = 20, 10000, 4999                      # draws raised from 1,000 to 10,000 in review (protocol change 9)


def count(ratio, L):
    return int(np.floor(BASE[L] * ratio + 0.5))


def person(a):
    root, sub = a; num = int(sub[1:]); runs, why = load(root, sub); assert why is None, (sub, why)
    out = np.empty((len(RATIOS), REPEATS, 24))
    for L in core.EPOCH_S:
        e = core.Epochs([r for r in runs if r[0] in TASK], 160.0, L); idx = e.pick(separate=True)
        if len(idx) < count(RATIOS[-1], L):
            return sub, None
        rng = np.random.default_rng([SEED, num, 5, L])
        for i, q in enumerate(RATIOS):
            for k in range(REPEATS):
                v = e.measure(rng.choice(idx, count(q, L), replace=False))
                for g, key in enumerate(core.GRID):
                    if key[2] == L:
                        out[i, k, g] = v[key]
    return sub, out


def random_split_p(X, n1, n2, rng):
    """Two-sided permutation p for each row, from random splits plus the observed one."""
    n = n1 + n2; W = np.full((SPLITS + 1, n), -1.0 / n2); W[0, :n1] = 1.0 / n1
    first = np.argsort(rng.random((SPLITS, n)), axis=1)[:, :n1]
    np.put_along_axis(W[1:], first, 1.0 / n1, axis=1)
    X = X - X.mean(1, keepdims=True); X = X / X.std(1, keepdims=True); D = np.abs(X @ W.T)
    return (D >= D[:, :1] - 1e-10).mean(1)


def rates(X, pool, n1, n2, ri, seed):
    """Share of draws with p < 0.05 for each of the 24 analyses. Group 1 has the larger amount."""
    rng = np.random.default_rng([SEED, seed]); D = np.array([rng.choice(pool, n1 + n2, replace=False) for _ in range(DRAWS)])
    K = rng.integers(0, REPEATS, D.shape); hit = np.empty((DRAWS, 24), bool); r = np.array([ri] * n1 + [0] * n2)
    V = X[D, r[None], K]                                       # draws x people x 24
    for g in range(24):
        p = np.concatenate([core.perm_p(v, n1, n2)[0] if n1 + n2 <= 15 else random_split_p(v, n1, n2, rng) for v in np.array_split(V[:, :, g], DRAWS // 1000)])
        hit[:, g] = p < 0.05
    return hit.mean(0)


def job(a):
    X, pool, n1, n2, ri, seed = a
    return rates(X, pool, n1, n2, ri, seed)


if __name__ == '__main__':
    root, npz, out = sys.argv[1:4]; subs = [str(s) for s in np.load(npz)['subs']]
    with ProcessPoolExecutor(6) as ex:
        R = [r for r in ex.map(person, [(root, s) for s in subs]) if r[1] is not None]
        X = np.array([r[1] for r in R]); n = len(X); print('people', n, 'of', len(subs)); assert np.isfinite(X).all()
        folds = np.array_split(np.random.default_rng(SEED + 2).permutation(n), 10)
        pools = [np.arange(n)] + [np.setdiff1d(np.arange(n), f) for f in folds]
        cells = [(n1, n2, i) for n1, n2, rs in SIZES for i, q in enumerate(RATIOS) if q in rs]
        H = list(ex.map(job, [(X, p, n1, n2, i, 1000 * c) for c, (n1, n2, i) in enumerate(cells) for p in pools]))
    H = np.array(H).reshape(len(cells), 11, 24); grid = ['|'.join(map(str, g)) for g in core.GRID]
    meas = np.array([g[0] for g in core.GRID]); names = {'lesson score': np.array([g == ('wpli', 'beta', 4) for g in core.GRID]), 'all 24': np.ones(24, bool)}
    names.update({m: meas == m for m in core.MEASURES}); names.update({g: np.array(grid) == g for g in grid})
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow('group_1 group_2 ratio pieces_4s_group_1 pieces_4s_group_2 people_available measures rate lo hi'.split())
        for (n1, n2, i), h in zip(cells, H):
            for name, s in names.items():
                v = h[:, s].mean(1); j = v[1:]; se = np.sqrt(.9 * ((j - j.mean()) ** 2).sum())
                row = [n1, n2, RATIOS[i], count(RATIOS[i], 4), BASE[4], n, name, round(v[0], 4), round(max(0, v[0] - 1.96 * se), 4), round(min(1, v[0] + 1.96 * se), 4)]
                w.writerow(row)
                if name in ('lesson score', 'all 24'): print(*row)
