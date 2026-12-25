"""Added after Study B was first run: repeat the 'same amount' level with 200 random picks, and with
one continuous stretch taken from 200 random places, to see how much the count depends on the pick.
Usage: python src/study_b_resample.py <ds008496 folder> results/study_b_resample.csv"""
import csv, glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import core, study_b
N = 200


def person(a):
    f, n = a
    sub = os.path.basename(f)[:7]; x, fs, _ = study_b.load(f); out = np.empty((2, N, 24)); act = 'activeai' in f
    es = {L: core.Epochs([('all', x)], fs, L) for L in core.EPOCH_S}
    for k in range(N):
        r = np.random.default_rng([1, int(sub[-3:]), k])
        for w in (0, 1):
            d = {}
            for L, e in es.items():
                i = e.pick(separate=True)
                if act:
                    s = r.integers(0, len(i) - n[L] + 1)
                    i = np.sort(r.choice(i, n[L], replace=False)) if w == 0 else i[s:s + n[L]]
                d.update(e.measure(i))
            out[w, k] = study_b.vec(d)
    return act, out


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(sys.argv[1], 'sub-*', 'eeg', '*_eeg.set'))); n = {2: 79, 4: 38}
    with ProcessPoolExecutor(6) as ex:
        R = list(ex.map(person, [(f, n) for f in files]))
    A = np.array([o for a, o in R if a]); P = np.array([o for a, o in R if not a]); rows, counts = [], []
    for w, name in enumerate(('scattered pieces', 'one continuous stretch')):
        p = np.array([core.perm_p(np.hstack([A[:, w, k].T, P[:, w, k].T]))[0] for k in range(N)]); c = (p < .05).sum(1); counts += [(name, i + 1, int(x)) for i, x in enumerate(c)]
        print(f'{name}: analyses with p<.05 per pick: median {np.median(c):.0f}, mean {c.mean():.2f}, 5th-95th pct {np.percentile(c, 5):.0f}-{np.percentile(c, 95):.0f}, max {c.max()}, share of picks with none {np.mean(c == 0):.2f}')
        for g, q in zip(core.GRID, (p < .05).mean(0)):
            rows.append(dict(pick=name, analysis='|'.join(map(str, g)), share_significant=round(q, 3)))
        rows.append(dict(pick=name, analysis='mean count of 24', share_significant=round(c.mean(), 3)))
    with open(sys.argv[2].replace('.csv', '_counts.csv'), 'w', newline='') as fh:    # how many of the 24 were significant in each pick
        wr = csv.writer(fh); wr.writerow(('pick', 'number', 'significant_of_24')); wr.writerows(counts)
    with open(sys.argv[2], 'w', newline='') as fh:
        wr = csv.DictWriter(fh, rows[0]); wr.writeheader(); wr.writerows(rows)
    for r in rows:
        if r['share_significant'] > 0.1: print(r)
