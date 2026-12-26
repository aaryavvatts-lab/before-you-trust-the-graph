"""Independent recalculation of Study B: Zenodo EDF files, MNE epochs, mne_connectivity and SciPy tests.
Usage: python src/verify_study_b.py results/zenodo_openneuro_match.csv results/markers.csv <Zenodo folder> results/study_b_people.csv results/study_b_tests.csv"""
import csv, hashlib, glob, os, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, mne, pandas as pd
import mne_connectivity as mc
from scipy import signal, stats
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')
FRONT = 'AF3 F3 F7 FC5 F4 F8 FC6 AF4'.split(); BACK = 'P7 P8 O1 O2'.split()
ALL = 'AF3 F7 F3 FC5 T7 P7 O1 O2 P8 T8 FC6 F4 F8 AF4'.split()
BANDS = dict(theta=(4, 8), alpha=(8, 13), beta=(13, 30))


def person(a):
    sub, edf, bads, marks = a
    raw = mne.io.read_raw_edf(edf, include=ALL, preload=True)
    raw = mne.io.RawArray(raw.get_data(), mne.create_info(raw.ch_names, raw.info['sfreq'], 'eeg')).reorder_channels(ALL)
    if np.median(np.abs(raw.get_data())) > 1:                  # file unit not recognised: values are microvolts
        raw.apply_function(lambda v: v * 1e-6)
    raw.set_montage('standard_1020'); raw.info['bads'] = bads
    raw.notch_filter(50).filter(1, 45)
    if bads:
        raw.interpolate_bads(reset_bads=True)
    raw.set_eeg_reference('average')
    out = {}
    for L in (2, 4):
        for cond in ('none', 'separate pieces', 'before-AI baseline'):
            parts = [raw]
            if cond.startswith('before'):
                parts = [raw.copy().crop(t, t + d - 1 / raw.info['sfreq']) for t, d in marks]
            E = np.concatenate([mne.make_fixed_length_epochs(r, L, overlap=L / 2 if cond == 'none' else 0, preload=True).get_data() for r in parts])
            E = E[np.ptp(E, axis=2).max(1) <= 400e-6][:, [ALL.index(c) for c in FRONT + BACK]]
            idx = (np.repeat(range(8), 4), np.tile(range(8, 12), 8)); sf = raw.info['sfreq']
            lo, hi = zip(*BANDS.values())
            C = mc.spectral_connectivity_epochs(E, method=['coh', 'wpli', 'wpli2_debiased'], indices=idx, sfreq=sf, mode='fourier',
                                                fmin=lo, fmax=hi, faverage=True)
            f, P = signal.periodogram(E * 1e6, sf, 'hann', detrend='constant'); P = P.mean(0)
            for bi, (b, (l, h)) in enumerate(BANDS.items()):
                for m, c in zip(('coherence', 'wpli', 'dwpli'), C):
                    out[cond, m, b, L] = c.get_data()[:, bi].mean()
                out[cond, 'power', b, L] = np.log10(P[:, (f >= l) & (f <= h)].mean(1)).mean()
    return sub, out


if __name__ == '__main__':
    match, markers, zen, people, tests = sys.argv[1:6]
    mk = pd.read_csv(markers); pp = pd.read_csv(people).set_index('sub'); jobs = []
    for r in csv.DictReader(open(match)):
        sub = r['openneuro'][:7]; m = mk[(mk['sub'] == sub) & mk.label.str.startswith('Eyes')]
        edf = next(f for f in glob.glob(os.path.join(zen, '**', '*.edf'), recursive=True) if hashlib.md5(open(f, 'rb').read()).hexdigest() == r['zenodo_md5'])
        b = pp.interpolated[sub]; jobs.append((sub, edf, b.split() if isinstance(b, str) else [], list(zip(m.onset_s, m.duration_s))))
    with ProcessPoolExecutor(6) as ex:
        V = dict(ex.map(person, jobs))
    T = pd.read_csv(tests); act = [s for s in V if pp.group[s] == 'active']; pas = [s for s in V if pp.group[s] == 'passive']
    dg, dp, agree, n = [], [], 0, 0
    for _, t in T[T.test.str.startswith('groups') & ~T.test.str.contains('same amount')].iterrows():
        k = (t.test[8:], t.measure, t.band, t.epoch_s); a, b = [V[s][k] for s in act], [V[s][k] for s in pas]
        p = stats.permutation_test((a, b), lambda x, y: abs(np.mean(x) - np.mean(y)), n_resamples=np.inf, alternative='greater').pvalue
        d = (np.mean(a) - np.mean(b)) / np.sqrt((7 * np.var(a, ddof=1) + 6 * np.var(b, ddof=1)) / 13) * (1 - 3 / 51)
        dg.append(abs(d - t.g)); dp.append(abs(p - t.p)); same = (p < .05) == (t.p < .05); agree += same; n += 1
        if not same: print('decision differs', k, 'p main', round(t.p, 4), 'p check', round(p, 4))
    print(f'{agree} of {n} decisions agree; largest difference in g {max(dg):.3f}, median {np.median(dg):.4f}; largest difference in p {max(dp):.4f}')
