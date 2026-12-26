"""Same people, different amounts of data: how beta-band measures change with minutes analysed.
Also writes the small table used in the lesson. Descriptive; no group test is done here.
In the lesson, "equal pieces" means the same number for all 15 people: the smallest number any person has (22). Each
person's score is the average over 200 random picks of that many pieces, so no single lucky pick decides the answer.
Usage: python src/length_curve.py <ds008496 folder> results/markers.csv results/length_curve.csv lesson/data/people.csv"""
import csv, glob, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
import core, study_b
MIN = [0.5, 1, 2, 4, 8, 16, 32]; REP = 40; L = 4; PICKS = 200


def count(f):
    x, fs, _ = study_b.load(f); return len(core.Epochs([('all', x)], fs, L).pick(separate=True))


def person(a):
    f, marks, common = a
    sub = os.path.basename(f)[:7]; grp = 'active' if 'activeai' in f else 'passive'
    x, fs, _ = study_b.load(f); e = core.Epochs([('all', x)], fs, L); i = e.pick(separate=True); rows = []
    r = np.random.default_rng([7, int(sub[-3:])])
    for m in MIN:
        n = int(m * 60 / L)
        if n > len(i):
            continue
        for _ in range(REP):
            s = r.integers(0, len(i) - n + 1); v = e.measure(i[s:s + n])
            rows.append([sub, grp, m, n] + [v[k, 'beta', L] for k in ('wpli', 'coherence', 'dwpli', 'power')])
    b = {}
    for lab, on, du in marks:
        b[lab] = x[:, int(on * fs):int((on + du) * fs)]
    be = core.Epochs([('eo', b['Eyes_Opened']), ('ec', b['Eyes_Closed'])], fs, 2)
    al = [10 ** be.measure(be.pick([k], True), study_b.POST)['power', 'alpha', 2] for k in ('eo', 'ec')]
    pick = np.random.default_rng([11, int(sub[-3:])])
    same = np.mean([e.measure(pick.choice(i, common, replace=False))['wpli', 'beta', L] for _ in range(PICKS)])
    base4 = core.Epochs([('eo', b['Eyes_Opened']), ('ec', b['Eyes_Closed'])], fs, L)
    w = lambda ep, ix: round(float(ep.measure(ix)['wpli', 'beta', L]), 6)
    les = dict(person=sub, group=grp, minutes_recorded=round(x.shape[1] / fs / 60, 2), pieces_used=len(i),
               connection_all_data=w(e, i), connection_equal_pieces=round(float(same), 6), connection_before_AI=w(base4, base4.pick(separate=True)),
               corrected_connection_all_data=round(float(e.measure(i)['dwpli', 'beta', L]), 6),
               alpha_eyes_open=round(float(al[0]), 4), alpha_eyes_closed=round(float(al[1]), 4))
    return rows, les


if __name__ == '__main__':
    root, markers, out, lesson = sys.argv[1:5]; mk = {}
    for r in csv.DictReader(open(markers)):
        if r['label'].startswith('Eyes'): mk.setdefault(r['sub'], []).append((r['label'], float(r['onset_s']), float(r['duration_s'])))
    files = sorted(glob.glob(os.path.join(root, 'sub-*', 'eeg', '*_eeg.set')))
    with ProcessPoolExecutor(6) as ex:
        common = min(ex.map(count, files)); print('pieces per person in the equal-pieces step', common)
        R = list(ex.map(person, [(f, mk[os.path.basename(f)[:7]], common) for f in files]))
    with open(out, 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow('sub group minutes pieces wpli coherence dwpli power'.split())
        for rows, _ in R: w.writerows([r[:4] + [round(float(v), 5) for v in r[4:]] for r in rows])
    with open(lesson, 'w', newline='') as fh:
        w = csv.DictWriter(fh, R[0][1]); w.writeheader(); w.writerows(l for _, l in R)
