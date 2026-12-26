"""Added in review, after all results were known: three small counts that explain the Study A results.
1. Which part of the rest recording causes the false alarms that remain for power?
2. When a strong signal is planted, does coherence rise or fall?
3. How often does luck alone give several of the 24 analyses at once?
Usage: python src/study_a_notes.py <study_a npz> results/study_a_notes.csv"""
import csv, sys
import numpy as np
import study_a_rates as R


def main(npz, out):
    z = np.load(npz, allow_pickle=False); X = z['X']; grid = list(z['grid'])
    c = {k: i for i, k in enumerate(z['conds'])}; strong = list(z['strengths']).index(1.0)
    D = R.draw(np.arange(len(X))); rows = []

    def add(note, analysis, value):
        rows.append(dict(note=note, analysis=analysis, share_of_draws=round(float(value), 4)))

    for short, name in (('eo_sep', 'eyes open only'), ('ec_sep', 'eyes closed only')):
        P, _ = R.tests(X[:, 0, c['session_same']], X[:, 0, c[short]], D)
        for j, g in enumerate(grid):
            if g.startswith('power'):
                add(f'false alarms, whole session cut to about two minutes vs rest, {name}', g, (P[:, j] < .05).mean())
    P, M = R.tests(X[:, strong, c['tasks_same']], X[:, 0, c['one_sep']], D)
    for j, g in enumerate(grid):
        if g.startswith('coherence'):
            add('strong planted signal, long group significantly higher', g, ((P[:, j] < .05) & (M[:, j] > 0)).mean())
            add('strong planted signal, long group significantly lower', g, ((P[:, j] < .05) & (M[:, j] < 0)).mean())
    P, _ = R.tests(X[:, 0, c['tasks_same']], X[:, 0, c['one_sep']], D); n = (P < .05).sum(1)
    for k in (1, 2, 4, 8):
        add(f'fair comparison, same activity: at least {k} of 24 significant', 'all 24', (n >= k).mean())
    with open(out, 'w', newline='') as fh:
        w = csv.DictWriter(fh, rows[0]); w.writeheader(); w.writerows(rows)
    for r in rows:
        print(r)


if __name__ == '__main__':
    main(*sys.argv[1:3])
