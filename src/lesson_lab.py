"""The Day 4 false-alarm lab with random numbers and no brain: many more made-up experiments than a class would run.
Usage: python src/lesson_lab.py results/lesson_lab.csv"""
import csv, sys
import numpy as np
import core
from study_c import random_split_p
EXPERIMENTS, SEED = 2000, 20270110


def score(answers):                                            # same formula as the student notebook
    return (np.abs(answers.sum(axis=0)) / np.abs(answers).sum(axis=0)).mean()


def rate(a, b, n1, n2, rng):
    S = np.array([[score(rng.normal(size=(n, 32))) for n in [a] * n1 + [b] * n2] for _ in range(EXPERIMENTS)])
    p = core.perm_p(S, n1, n2)[0] if n1 + n2 <= 15 else random_split_p(S, n1, n2, rng)
    return (p < .05).mean()


if __name__ == '__main__':
    with open(sys.argv[1], 'w', newline='') as fh:
        w = csv.writer(fh); w.writerow('group_1 group_2 pieces_group_1 pieces_group_2 ratio experiments false_alarm_rate'.split())
        for i, (n1, n2, a) in enumerate([(8, 7, a) for a in (38, 42, 45, 50, 57, 76, 100, 500)] + [(n, n, a) for n in (5, 12, 20) for a in (38, 50, 76)]):
            r = rate(a, 38, n1, n2, np.random.default_rng([SEED, i])); row = [n1, n2, a, 38, round(a / 38, 2), EXPERIMENTS, round(r, 4)]
            w.writerow(row); print(*row)
