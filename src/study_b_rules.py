"""Added in review: how much the answer for the lesson's score (wPLI, 13-30 Hz, 4 s) depends on the way recordings are matched.
Each rule is repeated with 2,000 random picks of pieces.
Usage: python src/study_b_rules.py <ds008496 folder> results/study_b_rules.csv"""
import csv, glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import core, study_b
N, L = 2000, 4


def pieces(f):
    x, fs, _ = study_b.load(f); e = core.Epochs([('all', x)], fs, L); return len(e.pick(separate=True))


def person(a):
    """Scores for one person at each requested number of pieces (None = all pieces)."""
    f, wanted = a; x, fs, _ = study_b.load(f); e = core.Epochs([('all', x)], fs, L); idx = e.pick(separate=True); out = {}
    k = (e.f >= 13) & (e.f <= 30); I = e.S.imag[idx][:, :, k]
    score = lambda j: (np.abs(I[j].sum(0)) / np.abs(I[j]).sum(0)).mean()
    for n in wanted:
        r = np.random.default_rng([13, int(os.path.basename(f)[4:7]), n or 0]); m = len(idx) if n is None else min(n, len(idx))
        out[n] = np.full(N, score(np.arange(len(idx)))) if m == len(idx) else np.array([score(r.choice(len(idx), m, replace=False)) for _ in range(N)])
    return out


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(sys.argv[1], 'sub-*', 'eeg', '*_eeg.set'))); act = np.array(['activeai' in f for f in files])
    with ProcessPoolExecutor(6) as ex:
        c = np.array(list(ex.map(pieces, files))); mid = int(np.median(c[~act])); low = int(c.min()); rest = int(np.sort(c)[1])
        S = list(ex.map(person, [(f, (None, low, rest, mid)) for f in files]))
    col = lambda n, keep: np.array([s[n] for s, k in zip(S, keep) if k]).T
    all15 = np.ones(len(files), bool); no_low = c > low
    rules = [('all data', col(None, act), col(None, ~act)),
             (f'everyone cut to {low} (the lesson)', col(low, act), col(low, ~act)),
             (f'without the person who has {low}, everyone else cut to {rest}', col(rest, act & no_low), col(rest, ~act & no_low)),
             (f'only the active group cut, to {mid}', col(mid, act), col(None, ~act)),
             (f'everyone capped at {mid}, short recordings kept', col(mid, act), col(mid, ~act))]
    with open(sys.argv[2], 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow('rule active passive picks mean_active mean_passive gap median_p p_5th p_95th share_p_below_05 share_active_lower'.split())
        for name, A, P in rules:
            p = core.perm_p(np.hstack([A, P]), A.shape[1], P.shape[1])[0]; d = P.mean(1) - A.mean(1)
            row = [name, A.shape[1], P.shape[1], N, *(round(float(v), 4) for v in (A.mean(), P.mean(), d.mean(), np.median(p), *np.percentile(p, [5, 95]), (p < .05).mean(), (d > 0).mean()))]
            w.writerow(row); print(*row, sep=' | ')
