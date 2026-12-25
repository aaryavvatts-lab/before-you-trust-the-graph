"""Added after Study B was first run: a stricter 'same amount'. All 15 people, not only the active group, are cut to
the smallest number of separate pieces that any person has. Repeated with 200 random picks.
Usage: python src/study_b_common.py <ds008496 folder> results/study_b_common.csv"""
import csv, glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import core, study_b
N = 200


def count(f):
    x, fs, _ = study_b.load(f); return [len(core.Epochs([('all', x)], fs, L).pick(separate=True)) for L in core.EPOCH_S]


def person(a):
    f, n = a; x, fs, _ = study_b.load(f); sub = os.path.basename(f)[:7]
    es = {L: core.Epochs([('all', x)], fs, L) for L in core.EPOCH_S}; out = np.empty((N, 24))
    for k in range(N):
        r = np.random.default_rng([2, int(sub[-3:]), k]); d = {}
        for L, e in es.items(): d.update(e.measure(np.sort(r.choice(e.pick(separate=True), n[L], replace=False))))
        out[k] = study_b.vec(d)
    return 'activeai' in f, out


if __name__ == '__main__':
    files = sorted(glob.glob(os.path.join(sys.argv[1], 'sub-*', 'eeg', '*_eeg.set')))
    with ProcessPoolExecutor(6) as ex:
        c = np.array(list(ex.map(count, files))); n = dict(zip(core.EPOCH_S, c.min(0).tolist())); print('pieces per person', c.tolist(), 'common', n)
        R = list(ex.map(person, [(f, n) for f in files]))
    A = np.array([o for a, o in R if a]); P = np.array([o for a, o in R if not a])
    p = np.array([core.perm_p(np.hstack([A[:, k].T, P[:, k].T]))[0] for k in range(N)]); s = (p < .05).sum(1)
    print(len(A), len(P), f'count of 24 per pick: median {np.median(s):.0f}, mean {s.mean():.2f}, max {s.max()}, share with none {np.mean(s == 0):.2f}')
    rows = [dict(analysis='|'.join(map(str, g)), mean_active=round(A[:, :, i].mean(), 4), mean_passive=round(P[:, :, i].mean(), 4), median_p=round(np.median(p[:, i]), 4), share_significant=round((p[:, i] < .05).mean(), 3)) for i, g in enumerate(core.GRID)]
    with open(sys.argv[2].replace('.csv', '_counts.csv'), 'w', newline='') as fh:    # how many of the 24 were significant in each pick
        wr = csv.writer(fh); wr.writerow(('number', 'significant_of_24')); wr.writerows([(i + 1, int(x)) for i, x in enumerate(s)])
    with open(sys.argv[2], 'w', newline='') as fh:
        w = csv.DictWriter(fh, rows[0]); w.writeheader(); w.writerows(rows)
    for r in rows:
        if r['share_significant'] > .05 or r['analysis'] == 'wpli|beta|4': print(r)
