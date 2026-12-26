"""How often does the exact Day 3 rule (average of 200 picks of 22 pieces) give a false alarm? See protocol change 11.
Usage: python src/study_c_lesson_rule.py <EEGMMIDB files folder> <study_a npz> results/study_c_lesson_rule.csv"""
import csv, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, mne
import core
from study_a_features import SEED, TASK, load
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')
SHORT = [22, 36, 37, 38, 39, 40, 63]; CUT, PICKS, REPEATS, DRAWS, NEED = 22, 200, 20, 10000, 300
RULES = ['all pieces', 'one pick of 22', 'average of 200 picks of 22']


def scores(im, idx, rng):
    """wPLI at 13-30 Hz with 4 s pieces, for the three rules. im: pieces x pairs x frequencies."""
    def f(W):                                                  # W: picks x pieces, 0 or 1
        F = im[idx].reshape(len(idx), -1); return (np.abs(W @ F) / (W @ np.abs(F))).mean(1)
    W = np.zeros((PICKS, len(idx))); np.put_along_axis(W, np.argsort(rng.random(W.shape), 1)[:, :CUT], 1, 1)
    v = f(W); return f(np.ones((1, len(idx))))[0], v[0], v.mean()


def person(a):
    root, sub = a; runs, why = load(root, sub); assert why is None, (sub, why)
    e = core.Epochs([r for r in runs if r[0] in TASK], 160.0, 4); idx = e.pick(separate=True)
    if len(idx) < NEED: return None
    lo, hi = core.BANDS['beta']; im = e.S.imag[:, :, (e.f >= lo) & (e.f <= hi)]; rng = np.random.default_rng([SEED, int(sub[1:]), 11])
    check = e.measure(idx)['wpli', 'beta', 4]; long = scores(im, idx, rng); assert abs(long[0] - check) < 1e-9
    return long, [[scores(im, rng.choice(idx, n, replace=False), rng) for _ in range(REPEATS)] for n in SHORT]


def rate(a):
    L, S, pool = a; rng = np.random.default_rng([SEED, 1100]); D = np.array([rng.choice(pool, 15, replace=False) for _ in range(DRAWS)])
    slot = np.argsort(rng.random((DRAWS, 7)), 1); K = rng.integers(0, REPEATS, (DRAWS, 7))
    V = np.concatenate([L[D[:, :8]], S[D[:, 8:], slot, K]], 1)
    return [(np.concatenate([core.perm_p(v)[0] for v in np.array_split(V[:, :, r], 10)]) < .05).mean() for r in range(3)]


if __name__ == '__main__':
    root, npz, out = sys.argv[1:4]; subs = [str(s) for s in np.load(npz)['subs']]
    with ProcessPoolExecutor(6) as ex:
        R = [r for r in ex.map(person, [(root, s) for s in subs]) if r]; L, S = np.array([r[0] for r in R]), np.array([r[1] for r in R]); n = len(L)
        folds = np.array_split(np.random.default_rng(SEED + 2).permutation(n), 10); H = np.array(list(ex.map(rate, [(L, S, p) for p in [np.arange(n)] + [np.setdiff1d(np.arange(n), f) for f in folds]])))
    w = csv.writer(open(out, 'w')); w.writerow('rule people rate lo hi mean_long mean_short'.split())
    for r, name in enumerate(RULES):
        v = H[0, r]; j = H[1:, r]; se = np.sqrt(.9 * ((j - j.mean()) ** 2).sum()); row = [name, n, round(v, 4), round(max(0, v - 1.96 * se), 4), round(min(1, v + 1.96 * se), 4), round(L[:, r].mean(), 4), round(S[..., r].mean(), 4)]; w.writerow(row); print(*row)
