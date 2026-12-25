"""Study A, step 1: measure every person under every recording condition. No groups are compared here.
Usage: python src/study_a_features.py <EEGMMIDB files folder> study_a.npz
For the looser repeat, set EPOCH_LIMIT_UV=1000 first."""
import glob, os, sys, warnings
from concurrent.futures import ProcessPoolExecutor
import numpy as np, mne
import core
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')

SEED = 20270110
REST = ['R01', 'R02']; TASK = [f'R{i:02d}' for i in range(3, 15)]
STRENGTHS = [0.0, 0.25, 0.5, 0.75, 1.0]
LAG = 2                                                       # samples at 160 Hz = 12.5 ms


def load(root, sub):
    runs, why = [], None
    for r in REST + TASK:
        f = os.path.join(root, sub, f'{sub}{r}.edf')
        if not os.path.exists(f):
            return None, f'{r} missing'
        raw = mne.io.read_raw_edf(f, preload=True)
        raw.rename_channels({c: c.strip('.').upper() for c in raw.ch_names})
        if raw.info['sfreq'] != 160:
            return None, f"{r} sampled at {raw.info['sfreq']:g} Hz"
        dur = raw.n_times / 160
        if dur < (55 if r in REST else 110):
            return None, f'{r} only {dur:.0f} s'
        raw.pick(core.CH14_UP).reorder_channels(core.CH14_UP)
        raw.notch_filter(60).filter(1, 45)
        x = raw.get_data(); runs.append((r, x - x.mean(0)))
    return runs, None


def plant(runs, k, rng):
    """Add a shared 4-30 Hz signal, delayed at posterior sites, scaled to each channel's own 4-30 Hz SD."""
    if k == 0:
        return runs
    out = []
    for name, x in runs:
        band = mne.filter.filter_data(x, 160, 4, 30)
        s = mne.filter.filter_data(rng.standard_normal(x.shape[1] + LAG), 160, 4, 30); s /= s.std()
        y = x.copy(); sd = band.std(1)
        fr, po = core.FP[:8], core.FP[8:]
        y[fr] += k * sd[fr, None] * s[LAG:]; y[po] += k * sd[po, None] * s[:-LAG]
        out.append((name, y))
    return out


def person(args):
    root, sub = args
    runs, why = load(root, sub)
    if runs is None:
        return sub, why, None, None
    num = int(sub[1:]); rows = {}; counts = {}
    one = TASK[np.random.default_rng([SEED, num, 1]).integers(12)]
    for ki, k in enumerate(STRENGTHS):
        planted = plant(runs, k, np.random.default_rng([SEED, num, 2]))
        for L in core.EPOCH_S:
            e = core.Epochs(planted, 160.0, L)
            sets = {'session_ov': e.pick(), 'session_sep': e.pick(separate=True),
                    'open_ov': e.pick(REST), 'open_sep': e.pick(REST, True),
                    'tasks_ov': e.pick(TASK), 'tasks_sep': e.pick(TASK, True),
                    'one_ov': e.pick([one]), 'one_sep': e.pick([one], True),
                    'eo_sep': e.pick(['R01'], True), 'ec_sep': e.pick(['R02'], True)}
            r = np.random.default_rng([SEED, num, 3, L])
            for long, short in (('session', 'open'), ('tasks', 'one')):
                n = min(len(sets[short + '_sep']), len(sets[long + '_sep']))
                sets[long + '_same'] = np.sort(r.choice(sets[long + '_sep'], n, replace=False))
            small = min(len(v) for v in sets.values())
            if small < 10:
                return sub, f'only {small} epochs left in one condition', None, None
            for name, idx in sets.items():
                if ki == 0:
                    counts[name, L] = len(idx)
                for g, v in e.measure(idx).items():
                    rows[ki, name, g] = v
    return sub, None, rows, counts


def main(root, out):
    subs = sorted(os.path.basename(d) for d in glob.glob(os.path.join(root, 'S*')))
    with ProcessPoolExecutor(6) as ex:
        res = list(ex.map(person, [(root, s) for s in subs]))
    ok = [r for r in res if r[1] is None]
    for s, why, *_ in res:
        if why:
            print('excluded', s, why)
    conds = sorted({k[1] for k in ok[0][2]})
    X = np.array([[[[r[2][ki, c, g] for g in core.GRID] for c in conds] for ki in range(len(STRENGTHS))] for r in ok])
    N = np.array([[[r[3][c, L] for L in core.EPOCH_S] for c in conds] for r in ok])
    assert np.isfinite(X).all()
    np.savez_compressed(out, X=X, N=N, subs=[r[0] for r in ok], conds=conds, strengths=STRENGTHS,
                        grid=['|'.join(map(str, g)) for g in core.GRID],
                        excluded=[f'{r[0]}: {r[1]}' for r in res if r[1]])
    print('people kept', len(ok), 'of', len(subs), 'array', X.shape)
    for c, n in zip(conds, np.median(N, axis=0)):
        print(f'median epochs {c:12s} 2 s: {n[0]:.0f}   4 s: {n[1]:.0f}')


if __name__ == '__main__':
    main(*sys.argv[1:3])
