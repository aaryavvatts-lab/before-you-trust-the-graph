"""Independent recalculation of the Study C lesson score: own epoching, mne_connectivity for wPLI, SciPy for the test, new random picks.
Only 8 and 7 people, separate four-second pieces, 13-30 Hz. Usage: python src/verify_study_c.py <EEGMMIDB files folder> <study_a npz> results/study_c.csv"""
import csv, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, mne
from mne_connectivity import spectral_connectivity_epochs
from scipy import stats
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')
FRONT = ['AF3', 'F3', 'F7', 'FC5', 'F4', 'F8', 'FC6', 'AF4']; BACK = ['P7', 'P8', 'O1', 'O2']; ALL14 = FRONT + BACK + ['T7', 'T8']
AMOUNTS = {1.25: 38, 2: 60, 1: 30}; PICKS, DRAWS = 6, 400


def person(a):
    root, sub = a; pieces = []
    for r in range(3, 15):
        raw = mne.io.read_raw_edf(f'{root}/{sub}/{sub}R{r:02d}.edf', preload=True); raw.rename_channels(lambda c: c.strip('.'))
        raw.rename_channels({c: c.upper() for c in raw.ch_names}); raw.pick([c.upper() for c in ALL14]); raw.reorder_channels([c.upper() for c in ALL14])
        raw.notch_filter(60).filter(1, 45).set_eeg_reference('average', projection=False)
        ep = mne.make_fixed_length_epochs(raw, duration=4, preload=True).get_data(); pieces.append(ep[np.ptp(ep, axis=2).max(1) <= 400e-6])
    E = np.concatenate(pieces)[:, :12]; rng = np.random.default_rng([99, int(sub[1:])])
    if len(E) < 300: return None
    ij = (np.repeat(np.arange(8), 4), np.tile(np.arange(8, 12), 8)); out = {}
    for q, n in AMOUNTS.items():
        out[q] = [spectral_connectivity_epochs(E[rng.choice(len(E), n, replace=False)], method='wpli', indices=ij, sfreq=160., fmin=13, fmax=30,
                                               mode='fourier', faverage=True, verbose=False).get_data().mean() for _ in range(PICKS)]
    return out


if __name__ == '__main__':
    root, npz, res = sys.argv[1:4]; subs = [str(s) for s in np.load(npz)['subs']]
    with ProcessPoolExecutor(6) as ex: P = [p for p in ex.map(person, [(root, s) for s in subs]) if p]
    main = {float(r['ratio']): float(r['rate']) for r in csv.DictReader(open(res)) if r['measures'] == 'lesson score' and (r['group_1'], r['group_2']) == ('8', '7')}
    rng = np.random.default_rng(4242); print('people', len(P))
    for q in sorted(AMOUNTS):
        hits = 0
        for _ in range(DRAWS):
            who = rng.choice(len(P), 15, replace=False); x = [P[i][q][rng.integers(PICKS)] for i in who[:8]]; y = [P[i][1][rng.integers(PICKS)] for i in who[8:]]
            hits += stats.permutation_test((x, y), lambda a, b, axis: np.abs(a.mean(axis) - b.mean(axis)), n_resamples=np.inf, alternative='greater', vectorized=True).pvalue < .05
        print(f'{q} times: this check {hits / DRAWS:.3f}   main result {main[q]:.3f}')
