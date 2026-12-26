"""The table that students use must give the numbers quoted in the lesson and the paper."""
import itertools, os
import numpy as np, pandas as pd, pytest

D = pd.read_csv(os.path.join(os.path.dirname(__file__), '..', 'lesson', 'data', 'people.csv'))
A, P = D[D.group == 'active'], D[D.group == 'passive']


def exact_p(a, b):
    x = np.r_[a, b]; k = len(a); real = abs(np.mean(a) - np.mean(b)); hits = n = 0
    for c in itertools.combinations(range(len(x)), k):
        m = x[list(c)].sum(); n += 1; hits += abs(m / k - (x.sum() - m) / (len(x) - k)) >= real - 1e-12
    return hits / n


@pytest.mark.parametrize('column, active, passive, p', [
    ('connection_all_data', .085, .216, .0002), ('connection_equal_pieces', .258, .266, .35), ('connection_before_AI', .345, .345, .99),
    ('corrected_connection_all_data', .007, .015, .23)])
def test_quoted_means_and_p(column, active, passive, p):
    a, b = A[column].to_numpy(), P[column].to_numpy()
    assert a.mean() == pytest.approx(active, abs=.0006) and b.mean() == pytest.approx(passive, abs=.0006) and exact_p(a, b) == pytest.approx(p, abs=.006 if p > .01 else 5e-5)


def test_groups_minutes_and_activity():
    assert (len(A), len(P)) == (8, 7) and D.pieces_used.min() == 22
    assert A.minutes_recorded.median() == pytest.approx(37.6, abs=.05) and P.minutes_recorded.median() == pytest.approx(2.8, abs=.05)
    assert (D.alpha_eyes_closed > D.alpha_eyes_open).all()
    assert exact_p(np.log(A.alpha_eyes_closed), np.log(P.alpha_eyes_open)) == pytest.approx(.0009, abs=5e-5)
    assert exact_p(np.log(A.alpha_eyes_open), np.log(P.alpha_eyes_open)) == pytest.approx(.47, abs=.006)
