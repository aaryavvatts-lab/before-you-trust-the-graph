import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))
import numpy as np, pytest
from scipy import signal, stats
import core

SF = 160.0


def noise(rng, seconds):
    return rng.standard_normal((14, int(seconds * SF))) * 1e-5


def test_grid_has_24_analyses():
    assert len(core.GRID) == 24 and len(core.FP) == 12 and len(core.II) == 32


def test_estimators_match_independent_library():
    mc = pytest.importorskip('mne_connectivity')
    x = noise(np.random.default_rng(0), 80); x[core.FP[8:]] += 0.7 * np.roll(x[core.FP[0]], 3)
    e = core.Epochs([('a', x)], SF, 2); idx = e.pick(separate=True); v = e.measure(idx)
    n = int(2 * SF); E = np.stack([x[core.FP, s:s + n] for s in range(0, x.shape[1] - n + 1, n)])
    assert len(E) == len(idx)
    for b, (lo, hi) in core.BANDS.items():
        r = mc.spectral_connectivity_epochs(E, method=['coh', 'wpli', 'wpli2_debiased'], indices=(core.II, core.JJ),
                                            sfreq=SF, fmin=lo, fmax=hi, mode='fourier', faverage=True, verbose=False)
        for m, c in zip(['coherence', 'wpli', 'dwpli'], r):
            assert v[m, b, 2] == pytest.approx(np.mean(c.get_data()), abs=0.01), (m, b)


def test_power_matches_scipy_welch():
    x = noise(np.random.default_rng(1), 60); e = core.Epochs([('a', x)], SF, 2)
    f, p = signal.welch(x[core.FP] * 1e6, SF, 'hann', int(2 * SF), int(SF), detrend='constant')
    k = (f >= 8) & (f <= 13)
    assert e.measure(e.pick())['power', 'alpha', 2] == pytest.approx(np.log10(p[:, k].mean(1)).mean(), rel=1e-6)


def test_overlap_and_run_edges():
    x = np.zeros((14, int(20 * SF))); e = core.Epochs([('a', x), ('b', x)], SF, 4)
    assert len(e.pick()) == 18 and len(e.pick(separate=True)) == 10 and len(e.pick(['a'], True)) == 5


def test_large_epochs_are_dropped():
    x = noise(np.random.default_rng(2), 20); x[5, 100] = 1e-3
    assert len(core.Epochs([('a', x)], SF, 2).pick(separate=True)) == 9


def test_permutation_p_matches_scipy():
    X = np.random.default_rng(3).standard_normal((5, 15)); X[0, :8] += 2
    p, d = core.perm_p(X)
    for row, pi, di in zip(X, p, d):
        # same two-sided definition as the protocol: share of splits with an absolute difference at least as large
        r = stats.permutation_test((row[:8], row[8:]), lambda a, b: abs(a.mean() - b.mean()), n_resamples=np.inf,
                                   alternative='greater')
        assert pi == pytest.approx(r.pvalue, abs=1e-9) and di == pytest.approx(row[:8].mean() - row[8:].mean())


def test_signflip():
    assert core.signflip_p(np.ones(8)) == pytest.approx(2 / 256)


def test_planted_lag_raises_wpli_but_common_signal_does_not():
    rng = np.random.default_rng(4); s = rng.standard_normal(int(200 * SF)) * 1e-5
    lag, zero = noise(rng, 200), noise(rng, 200)
    lag[core.FP[:8]] += s; lag[core.FP[8:]] += np.roll(s, 2); zero[core.FP] += s
    base = noise(rng, 200); f = lambda x: core.Epochs([('a', x)], SF, 2)
    vals = [f(x).measure(f(x).pick(separate=True))['dwpli', 'beta', 2] for x in (base, zero, lag)]
    assert vals[2] > 0.3 and abs(vals[0]) < 0.02 and abs(vals[1]) < 0.02


def test_equal_length_noise_gives_about_five_percent():
    rng = np.random.default_rng(5); X = rng.standard_normal((4000, 15))
    assert (core.perm_p(X)[0] < 0.05).mean() == pytest.approx(0.05, abs=0.012)
