"""EEG measures, epoching and exact tests used by both studies (see protocol/ANALYSIS_PROTOCOL.md)."""
from itertools import combinations
import os
import numpy as np

CH14 = ['AF3', 'F7', 'F3', 'FC5', 'T7', 'P7', 'O1', 'O2', 'P8', 'T8', 'FC6', 'F4', 'F8', 'AF4']
CH14_UP = [c.upper() for c in CH14]
FRONTAL = ['AF3', 'F3', 'F7', 'FC5', 'F4', 'F8', 'FC6', 'AF4']
POSTERIOR = ['P7', 'P8', 'O1', 'O2']
FP = [CH14.index(c) for c in FRONTAL + POSTERIOR]            # the 12 channels used in the measures
II = np.repeat(np.arange(8), 4)                              # frontal member of each of the 32 pairs
JJ = np.tile(np.arange(8, 12), 8)                            # posterior member
BANDS = {'theta': (4, 8), 'alpha': (8, 13), 'beta': (13, 30)}
MEASURES = ['coherence', 'wpli', 'dwpli', 'power']
EPOCH_S = [2, 4]
GRID = [(m, b, L) for m in MEASURES for b in BANDS for L in EPOCH_S]
REJECT_V = float(os.environ.get('EPOCH_LIMIT_UV', 400)) * 1e-6    # peak to peak; 1000 is used only for the robustness run


def epoch_starts(n_times, sfreq, length_s):
    """Start samples at 50% overlap. Every second epoch (even index) gives the non-overlapping set."""
    n = int(round(length_s * sfreq)); step = n // 2
    return np.arange(0, n_times - n + 1, step), n


class Epochs:
    """Cross-spectra of every epoch, with labels, so any subset can be measured without refitting."""

    def __init__(self, runs, sfreq, length_s):
        """runs: list of (label, array 14 x time in volts)."""
        S, P, lab, even = [], [], [], []
        for name, x in runs:
            st, n = epoch_starts(x.shape[1], sfreq, length_s)
            if not len(st):
                continue
            E = np.stack([x[:, s:s + n] for s in st])
            ok = np.ptp(E, axis=2).max(axis=1) <= REJECT_V
            E = E[:, FP, :]
            f = np.fft.rfftfreq(n, 1 / sfreq); keep = (f >= 4) & (f <= 30)
            w = np.hanning(n + 1)[:-1]
            X = np.fft.rfft((E - E.mean(2, keepdims=True)) * w, axis=2)[:, :, keep]
            X = X[ok] * np.sqrt(2 / (sfreq * (w ** 2).sum())) * 1e6             # density in uV^2/Hz
            S.append(X[:, II] * np.conj(X[:, JJ])); P.append(np.abs(X) ** 2)
            lab += [name] * int(ok.sum()); even.append((np.arange(len(st)) % 2 == 0)[ok])
        self.f = f[keep]; self.S = np.concatenate(S); self.P = np.concatenate(P)
        self.label = np.array(lab); self.even = np.concatenate(even); self.length_s = length_s

    def pick(self, labels=None, separate=False):
        m = np.ones(len(self.label), bool) if labels is None else np.isin(self.label, labels)
        return np.flatnonzero(m & self.even if separate else m)

    def measure(self, idx, power_channels=None):
        """dict (measure, band, epoch length) -> value for the chosen epochs."""
        S = self.S[idx]; P = self.P[idx]; out = {}
        im = S.imag
        s1, a1, s2 = im.sum(0), np.abs(im).sum(0), (im ** 2).sum(0)
        Pm = P.mean(0)
        coh = np.abs(S.mean(0)) / np.sqrt(Pm[II] * Pm[JJ])
        wpli = np.abs(s1) / a1
        dw = (s1 ** 2 - s2) / (a1 ** 2 - s2)
        pc = slice(None) if power_channels is None else power_channels
        for b, (lo, hi) in BANDS.items():
            k = (self.f >= lo) & (self.f <= hi)
            out['coherence', b, self.length_s] = coh[:, k].mean()
            out['wpli', b, self.length_s] = wpli[:, k].mean()
            out['dwpli', b, self.length_s] = dw[:, k].mean()
            out['power', b, self.length_s] = np.log10(Pm[pc][:, k].mean(1)).mean()
        return out


# ---------- exact tests ----------
def _perm_matrix(n1, n2):
    n = n1 + n2
    M = np.full((len(list(combinations(range(n), n1))), n), -1.0 / n2)
    for r, c in enumerate(combinations(range(n), n1)):
        M[r, list(c)] = 1.0 / n1
    return M                                                  # row 0 is the observed labelling


_CACHE = {}


def perm_p(X, n1=8, n2=7):
    """Two-sided exact permutation p for each row of X (first n1 columns = group 1). Returns p, mean difference."""
    M = _CACHE.setdefault((n1, n2), _perm_matrix(n1, n2))
    X = np.atleast_2d(np.asarray(X, float))
    X = X - X.mean(1, keepdims=True)
    sd = X.std(1, keepdims=True); sd[sd == 0] = 1
    D = (X / sd) @ M.T
    obs = D[:, 0]
    return (np.abs(D) >= np.abs(obs)[:, None] - 1e-10).mean(1), obs * sd[:, 0]


def signflip_p(d):
    """Two-sided exact sign-flip p for paired differences."""
    d = np.asarray(d, float); n = len(d)
    signs = 1 - 2 * ((np.arange(2 ** n)[:, None] >> np.arange(n)) & 1)
    t = signs @ d / n
    return float((np.abs(t) >= abs(d.mean()) - 1e-12 * max(1e-300, np.abs(d).max())).mean())


def hedges_g(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float); n1, n2 = len(a), len(b)
    sp = np.sqrt(((n1 - 1) * a.var(ddof=1) + (n2 - 1) * b.var(ddof=1)) / (n1 + n2 - 2))
    return float((a.mean() - b.mean()) / sp * (1 - 3 / (4 * (n1 + n2) - 9)))


def boot_g(a, b, n=5000, seed=1):
    r = np.random.default_rng(seed); a, b = np.asarray(a, float), np.asarray(b, float); out = []
    while len(out) < n:
        x, y = r.choice(a, len(a)), r.choice(b, len(b))
        if x.std() + y.std() > 0:
            out.append(hedges_g(x, y))
    return tuple(np.percentile(out, [2.5, 97.5]))
