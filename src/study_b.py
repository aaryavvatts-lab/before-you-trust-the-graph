"""Study B: walk the AI-writing dataset (ds008496 plus its Zenodo markers) through the checks.
Usage: python src/study_b.py <ds008496 folder> <marker table CSV> results/study_b_tests.csv [folder of cleaned epochs]
The last folder is optional and only feeds the planned repeat on cleaned recordings."""
import csv, glob, os, sys, warnings
import numpy as np, mne
import core
from match_zenodo_openneuro import openneuro
from pymatreader import read_mat
warnings.filterwarnings('ignore'); mne.set_log_level('ERROR')

SEED = 20270110
POST = [8, 9, 10, 11]                                          # P7 P8 O1 O2 inside the 12 measured channels


def poor_contacts(set_path, share=0.80):
    m = read_mat(set_path); e = m.get('EEG', m); lab = list(e['chanlocs']['labels'])
    d = np.memmap(set_path[:-4] + '.fdt', dtype=np.float32, mode='r', shape=(int(e['nbchan']), int(e['pnts'])), order='F')
    return [c for c in core.CH14 if (np.asarray(d[lab.index('CQ_' + c)]) >= 4).mean() < share]


def load(set_path):
    x, fs = openneuro(set_path)
    raw = mne.io.RawArray(x * 1e-6, mne.create_info(core.CH14, fs, 'eeg'))
    raw.set_montage('standard_1020'); raw.info['bads'] = poor_contacts(set_path)
    raw.notch_filter(50).filter(1, 45)
    bads = list(raw.info['bads'])
    if bads:
        raw.interpolate_bads(reset_bads=True)
    x = raw.get_data()
    return x - x.mean(0), fs, bads


def vec(d):
    return np.array([d[g] for g in core.GRID if g in d])


def group_table(name, A, P, grid, rows):
    p, m = core.perm_p(np.hstack([A.T, P.T]))
    for i, g in enumerate(grid):
        lo, hi = core.boot_g(A[:, i], P[:, i])
        rows.append(dict(test=name, measure=g[0], band=g[1], epoch_s=g[2], mean_1=A[:, i].mean(), mean_2=P[:, i].mean(),
                         p=p[i], g=core.hedges_g(A[:, i], P[:, i]), g_lo=lo, g_hi=hi))


def paired_table(name, X, Y, grid, rows):
    for i, g in enumerate(grid):
        d = X[:, i] - Y[:, i]
        rows.append(dict(test=name, measure=g[0], band=g[1], epoch_s=g[2], mean_1=X[:, i].mean(), mean_2=Y[:, i].mean(),
                         p=core.signflip_p(d), g=d.mean() / d.std(ddof=1), g_lo='', g_hi=''))


def main(root, markers, out, clean=None):
    mk = {}
    for r in csv.DictReader(open(markers)):
        mk.setdefault(r['sub'], []).append((r['label'], float(r['onset_s']), float(r['duration_s'])))
    files = sorted(glob.glob(os.path.join(root, 'sub-*', 'eeg', '*_eeg.set')))
    F, info = {}, []
    alpha = []
    for f in files:
        sub = os.path.basename(f).split('_')[0]; grp = 'active' if 'activeai' in f else 'passive'
        x, fs, bads = load(f); seg = lambda a, b: x[:, int(round(a * fs)):int(round(b * fs))]
        m = mk[sub]; end = x.shape[1] / fs
        eo = next(v for v in m if v[0] == 'Eyes_Opened'); ec = next(v for v in m if v[0] == 'Eyes_Closed')
        base = [('eo', seg(eo[1], eo[1] + eo[2])), ('ec', seg(ec[1], ec[1] + ec[2]))]
        rec = dict(sub=sub, group=grp, seconds=round(end, 1), interpolated=' '.join(bads)); F[sub] = dict(group=grp)
        blocks = None
        if grp == 'active':
            i_d = next(i for i, v in enumerate(m) if v[0] == 'dengan_AI')
            i_t = max(i for i, v in enumerate(m[:i_d]) if v[0] == 'tanpa_AI')
            blocks = [('without', seg(m[i_t][1], m[i_d][1])), ('with', seg(m[i_d][1], m[i_d + 1][1]))]
        for L in core.EPOCH_S:
            whole = core.Epochs([('all', x)], fs, L); b = core.Epochs(base, fs, L)
            F[sub][L] = dict(whole=whole, base=b, blocks=core.Epochs(blocks, fs, L) if blocks else None)
            rec[f'epochs_none_{L}s'] = len(whole.pick()); rec[f'epochs_separate_{L}s'] = len(whole.pick(separate=True))
            rec[f'epochs_baseline_{L}s'] = len(b.pick(separate=True))
            alpha.append(dict(sub=sub, epoch_s=L,
                              open=b.measure(b.pick(['eo'], True), POST)['power', 'alpha', L],
                              closed=b.measure(b.pick(['ec'], True), POST)['power', 'alpha', L]))
        info.append(rec)
    act = [s for s in F if F[s]['group'] == 'active']; pas = [s for s in F if F[s]['group'] == 'passive']
    n_short = {L: int(np.median([len(F[s][L]['whole'].pick(separate=True)) for s in pas])) for L in core.EPOCH_S}

    def feats(subs, kind, src='whole'):
        out = []
        for s in subs:
            d = {}
            for L in core.EPOCH_S:
                e = F[s][L][src]
                if kind == 'none': idx = e.pick()
                elif kind == 'same':
                    idx = e.pick(separate=True); r = np.random.default_rng([SEED, int(s[-3:]), L])
                    idx = np.sort(r.choice(idx, min(len(idx), n_short[L]), replace=False)) if s in act else idx
                else: idx = e.pick(None if kind == 'separate' else [kind], True)
                d.update(e.measure(idx))
            out.append(vec(d))
        return np.array(out)

    rows = []
    group_table('groups: none', feats(act, 'none'), feats(pas, 'none'), core.GRID, rows)
    group_table('groups: separate pieces', feats(act, 'separate'), feats(pas, 'separate'), core.GRID, rows)
    group_table('groups: same amount', feats(act, 'same'), feats(pas, 'separate'), core.GRID, rows)
    group_table('groups: before-AI baseline', feats(act, 'separate', 'base'), feats(pas, 'separate', 'base'), core.GRID, rows)
    paired_table('active only: whole vs own baseline', feats(act, 'separate'), feats(act, 'separate', 'base'), core.GRID, rows)
    # exploratory: first without-AI block vs first with-AI block, equal numbers of epochs
    W, V = [], []
    for s in act:
        a, b = {}, {}
        for L in core.EPOCH_S:
            e = F[s][L]['blocks']; i, j = e.pick(['without'], True), e.pick(['with'], True); n = min(len(i), len(j))
            a.update(e.measure(i[:n])); b.update(e.measure(j[:n]))
        W.append(vec(a)); V.append(vec(b))
    paired_table('EXPLORATORY active only: with-AI vs without-AI block', np.array(V), np.array(W), core.GRID, rows)
    if clean:
        rows += robustness(clean, mk, act, pas)
    for name, R in (('tests', rows), ('people', info), ('alpha', alpha)):
        with open(f'{out}_{name}.csv', 'w', newline='') as fh:
            w = csv.DictWriter(fh, R[0]); w.writeheader(); w.writerows(R)
    for L in core.EPOCH_S:
        d = np.array([a['closed'] - a['open'] for a in alpha if a['epoch_s'] == L])
        print(f'known answer, {L} s: closed > open in {(d > 0).sum()} of {len(d)}, ratio {10 ** d.mean():.2f}, p = {core.signflip_p(d):.5f}')
    for t in dict.fromkeys(r['test'] for r in rows):
        R = [r for r in rows if r['test'] == t]; s = [r for r in R if r['p'] < 0.05]
        print(f"{t:55s} p<.05 in {len(s):2d} of {len(R)}  (first lower {sum(r['mean_1'] < r['mean_2'] for r in s)})  median |g| {np.median([abs(r['g']) for r in R]):.2f}")
    print('short group median epochs', n_short)


def robustness(clean, mk, act, pas):
    """Same group tests on the earlier component-cleaned 4 s epochs (12 analyses)."""
    grid = [g for g in core.GRID if g[2] == 4]; E = {}
    for s in act + pas:
        ep = mne.read_epochs(os.path.join(clean, f'{s}_clean-epo.fif')).pick(core.CH14).reorder_channels(core.CH14)
        fs = ep.info['sfreq']; t = (ep.events[:, 0] - ep.first_samp if hasattr(ep, 'first_samp') else ep.events[:, 0]) / fs
        runs = [(f'{i}', x) for i, x in enumerate(ep.get_data())]
        e = core.Epochs(runs, fs, (ep.get_data().shape[2]) / fs); e.length_s = 4
        kept = e.label.astype(int); tt = t[kept]; e.even = np.round(tt / 2).astype(int) % 2 == 0
        ok = np.zeros(len(tt), bool)
        for lab, a, d in mk[s]:
            if lab.startswith('Eyes'): ok |= (tt >= a) & (tt + 4 <= a + d + 0.01)
        E[s] = (e, ok)
    n = int(np.median([E[s][0].even.sum() for s in pas])); rows = []
    def f(subs, kind):
        out = []
        for s in subs:
            e, ok = E[s]
            idx = {'none': np.arange(len(e.even)), 'separate': np.flatnonzero(e.even), 'base': np.flatnonzero(ok)}.get(kind)
            if kind == 'same':
                idx = np.flatnonzero(e.even)
                if s in act: idx = np.sort(np.random.default_rng([SEED, int(s[-3:])]).choice(idx, n, replace=False))
            out.append(np.array([e.measure(idx)[g] for g in grid]))
        return np.array(out)
    group_table('ROBUST groups: none', f(act, 'none'), f(pas, 'none'), grid, rows)
    group_table('ROBUST groups: separate pieces', f(act, 'separate'), f(pas, 'separate'), grid, rows)
    group_table('ROBUST groups: same amount', f(act, 'same'), f(pas, 'separate'), grid, rows)
    group_table('ROBUST groups: before-AI baseline', f(act, 'base'), f(pas, 'base'), grid, rows)
    print('robustness baseline epochs per person', {s: int(E[s][1].sum()) for s in E})
    return rows


if __name__ == '__main__':
    main(*sys.argv[1:])
