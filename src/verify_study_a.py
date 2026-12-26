"""Independent recalculation of Study A.
Part 1: re-measure 12 people with MNE epochs and mne_connectivity and compare with the stored values.
Part 2: recount false alarms with different random groups and a separately written exact test.
Usage: python src/verify_study_a.py <EEGMMIDB files folder> <study_a npz> results/study_a_rates.csv"""
import itertools, os, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, mne, mne_connectivity as mc
from scipy import signal
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')
SITES = 'AF3 F7 F3 FC5 T7 P7 O1 O2 P8 T8 FC6 F4 F8 AF4'.split()
FRONT = 'AF3 F3 F7 FC5 F4 F8 FC6 AF4'.split(); BACK = 'P7 P8 O1 O2'.split()
BANDS = dict(theta=(4, 8), alpha=(8, 13), beta=(13, 30))


def remeasure(a):
    root, sub, limit = a; E = {}
    for r in range(1, 15):
        raw = mne.io.read_raw_edf(os.path.join(root, sub, f'{sub}R{r:02d}.edf'), preload=True)
        raw.rename_channels(lambda c: c.replace('.', '').upper()); raw.pick(SITES).reorder_channels(SITES)
        raw.notch_filter(60).filter(1, 45); raw.set_eeg_reference('average', projection=False)
        for L in (2, 4):
            for ov in (0, L / 2):
                e = mne.make_fixed_length_epochs(raw, L, overlap=ov, preload=True).get_data()
                E[r, L, ov > 0] = e[np.ptp(e, axis=2).max(1) <= limit * 1e-6][:, [SITES.index(c) for c in FRONT + BACK]]
    out = {}; pair = (np.repeat(range(8), 4), np.tile(range(8, 12), 8)); lo, hi = zip(*BANDS.values())
    for cond, runs, ov in (('session_ov', range(1, 15), True), ('session_sep', range(1, 15), False), ('open_ov', (1, 2), True),
                           ('open_sep', (1, 2), False), ('tasks_ov', range(3, 15), True), ('ec_sep', (2,), False)):
        for L in (2, 4):
            X = np.concatenate([E[r, L, ov] for r in runs])
            C = mc.spectral_connectivity_epochs(X, method=['coh', 'wpli', 'wpli2_debiased'], indices=pair, sfreq=160, mode='fourier',
                                                fmin=lo, fmax=hi, faverage=True)
            f, P = signal.periodogram(X * 1e6, 160, 'hann', detrend='constant'); P = P.mean(0)
            for i, (b, (l, h)) in enumerate(BANDS.items()):
                for m, c in zip(('coherence', 'wpli', 'dwpli'), C):
                    out[cond, f'{m}|{b}|{L}'] = c.get_data()[:, i].mean()
                out[cond, f'power|{b}|{L}'] = np.log10(P[:, (f >= l) & (f <= h)].mean(1)).mean()
    return sub, out


PICKS = np.array(list(itertools.combinations(range(15), 8)))


def alarm(x):
    """x: 15 values, first 8 = long group. Compares sums of 8 people instead of group means."""
    s = x[PICKS].sum(1); centre = x.sum() * 8 / 15
    return np.mean(np.abs(s - centre) >= abs(x[:8].sum() - centre) * (1 - 1e-9)) < 0.05


def main(root, npz, rates, limit=400, draws=1000):
    import csv
    z = np.load(npz); X, conds, grid, subs = z['X'], list(z['conds']), list(z['grid']), list(z['subs'])
    pick = np.random.default_rng(5).choice(len(subs), 12, replace=False)
    with ProcessPoolExecutor(3) as ex:
        R = dict(ex.map(remeasure, [(root, subs[i], float(limit)) for i in pick]))
    d = [(abs(v - X[subs.index(s), 0, conds.index(c), grid.index(g)]), s, c, g) for s, o in R.items() for (c, g), v in o.items()]
    print(f'Part 1: {len(d)} values from 12 people; largest difference {max(d)[0]:.2e} at {max(d)[1:]}, median {np.median([x[0] for x in d]):.1e}')
    main_rates = {(r['situation'], r['level']): r for r in csv.DictReader(open(rates))
                  if r['kind'] == 'false alarm' and r['measures'] == 'all 24' and r['statistic'] == 'mean rate'}
    pairs = {('different activity', 'none'): ('session_ov', 'open_ov'), ('different activity', 'separate pieces'): ('session_sep', 'open_sep'),
             ('different activity', 'same amount'): ('session_same', 'open_sep'), ('different activity', 'same amount + activity'): ('open_sep', 'open_sep'),
             ('same activity', 'none'): ('tasks_ov', 'one_ov'), ('same activity', 'separate pieces'): ('tasks_sep', 'one_sep'),
             ('same activity', 'same amount'): ('tasks_same', 'one_sep'), ('same activity', 'same amount + activity'): ('one_sep', 'one_sep')}
    rng = np.random.default_rng(987654); people = [rng.permutation(len(subs))[:15] for _ in range(int(draws))]
    for k, (a, b) in pairs.items():
        A, B = X[:, 0, conds.index(a)], X[:, 0, conds.index(b)]
        r = np.mean([[alarm(np.r_[A[p[:8], g], B[p[8:], g]]) for g in range(24)] for p in people])
        m = main_rates[k]; print(f"Part 2: {k[0]:20s} {k[1]:24s} main {float(m['rate']):.3f} [{m['lo']}, {m['hi']}]  recount {r:.3f}", flush=True)


if __name__ == '__main__':
    main(*sys.argv[1:])
