"""Study A: why each excluded person was left out, one row per person.
Usage: python src/study_a_exclusions.py <EEGMMIDB files folder> <study_a.npz> results/study_a_exclusions.csv"""
import csv, os, sys, warnings
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
import numpy as np, mne
import core
import study_a_features as A
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')


def reason(args):
    root, sub = args; runs, why = A.load(root, sub)
    if runs is None: return sub, 'recording fault', why
    num = int(sub[1:]); one = A.TASK[np.random.default_rng([A.SEED, num, 1]).integers(12)]
    for k in A.STRENGTHS:                                     # same order as in study_a_features.py
        short = []
        for L in core.EPOCH_S:
            e = core.Epochs(A.plant(runs, k, np.random.default_rng([A.SEED, num, 2])), 160.0, L)
            for part, sets in (('rest', (['R01'], ['R02'])), ('task', ([one],))):
                n = min(len(e.pick(r, True)) for r in sets)
                if n < 10: short.append((part, n, L))
        if short:                                             # a person short of both is counted under rest
            part = 'rest' if any(x[0] == 'rest' for x in short) else 'task'; n, L = next(x[1:] for x in short if x[0] == part)
            why = f'too few clean pieces of {part}' if k == 0 else 'too few clean pieces after the signal was added'
            return sub, why, f'{n} pieces of {L} s, {part}, signal strength {k:g}'
    return sub, 'not excluded', ''


if __name__ == '__main__':
    root, npz, out = sys.argv[1:4]; subs = [x.split(':')[0] for x in np.load(npz)['excluded']]
    with ProcessPoolExecutor(6) as ex: rows = list(ex.map(reason, [(root, s) for s in subs]))
    w = csv.writer(open(out, 'w')); w.writerow(['person', 'reason', 'detail']); w.writerows(rows); print(len(rows), Counter(r[1] for r in rows))
