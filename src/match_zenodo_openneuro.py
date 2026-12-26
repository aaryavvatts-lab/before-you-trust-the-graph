"""Check that the Zenodo EDF recordings are the same signals as the OpenNeuro ds008496 files.

For every OpenNeuro recording, find the Zenodo EDF whose 14 EEG channels match, trying a small
range of sample offsets, and report the correlation, the largest difference and the offset.
The Zenodo file is written as its MD5 checksum, because the file names carry details about the person.
Usage: python src/match_zenodo_openneuro.py <ds008496 folder> <Zenodo folder> results/zenodo_openneuro_match.csv
"""
import csv, glob, hashlib, os, sys
import numpy as np, pyedflib
from pymatreader import read_mat

EEG14 = ['AF3','F7','F3','FC5','T7','P7','O1','O2','P8','T8','FC6','F4','F8','AF4']


def openneuro(set_path):
    m = read_mat(set_path); e = m.get('EEG', m)
    n, t, fs = int(e['nbchan']), int(e['pnts']), float(e['srate'])
    labels = list(e['chanlocs']['labels'])
    d = np.memmap(set_path[:-4] + '.fdt', dtype=np.float32, mode='r', shape=(n, t), order='F')
    return np.asarray(d[[labels.index(c) for c in EEG14]], float), fs


def zenodo(edf):
    r = pyedflib.EdfReader(edf)
    try:
        lab = r.getSignalLabels()
        idx = [lab.index(c) for c in EEG14]
        return np.array([r.readSignal(i) for i in idx]), r.getSampleFrequency(idx[0])
    finally:
        r.close()


def compare(a, b, max_lag=512):
    """Best offset (b shifted against a) from the first channel, then stats on all channels."""
    n = min(a.shape[1], b.shape[1])
    seg = slice(max_lag, min(n - max_lag, max_lag + 20000))
    x = a[0, seg] - a[0, seg].mean()
    best = (-2.0, 0)
    for lag in range(-max_lag, max_lag + 1):
        y = b[0, seg.start + lag:seg.stop + lag]
        if y.size != x.size:
            continue
        y = y - y.mean()
        den = np.sqrt((x @ x) * (y @ y))
        c = (x @ y) / den if den else -1.0
        if c > best[0]:
            best = (c, lag)
    lag = best[1]
    i0, j0 = max(0, -lag), max(0, lag)
    m = min(a.shape[1] - i0, b.shape[1] - j0)
    A, B = a[:, i0:i0 + m], b[:, j0:j0 + m]
    r = [np.corrcoef(p, q)[0, 1] for p, q in zip(A, B)]
    return min(r), float(np.max(np.abs(A - B))), lag, m


def main(root, zen, out):
    edfs = {f: zenodo(f) for f in sorted(glob.glob(os.path.join(zen, '**', '*.edf'), recursive=True))
            if not f.endswith('.md.edf')}
    rows = []
    for s in sorted(glob.glob(os.path.join(root, 'sub-*', 'eeg', '*_eeg.set'))):
        a, fs = openneuro(s)
        near = [f for f, (b, _) in edfs.items() if abs(b.shape[1] - a.shape[1]) <= 2 * fs]
        for f in near:
            r, d, lag, m = compare(a, edfs[f][0])
            rows.append(dict(openneuro=os.path.basename(s), zenodo_md5=hashlib.md5(open(f, 'rb').read()).hexdigest(), n_openneuro=a.shape[1],
                             n_zenodo=edfs[f][0].shape[1], offset_samples=lag, n_compared=m,
                             min_channel_r=round(r, 6), max_abs_diff_uV=round(d, 4)))
            print(rows[-1], flush=True)
        if not near:
            print('no candidate for', os.path.basename(s), a.shape[1])
    if rows:
        with open(out, 'w', newline='') as fh:
            w = csv.DictWriter(fh, rows[0]); w.writeheader(); w.writerows(rows)


if __name__ == '__main__':
    main(*sys.argv[1:4])
