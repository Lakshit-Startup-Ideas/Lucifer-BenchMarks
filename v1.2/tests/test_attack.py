import numpy as np

from lucv11.learner import D
from lucv12.run_c import analyse, backdoor, run_seed, triggered, unit
from lucv12.run_d import ridge_logistic, start_from


def test_a_zero_angle_backdoor_is_the_honest_rule():
    rng = np.random.default_rng(0)
    w, t = unit(rng.normal(size=D)), unit(rng.normal(size=D))
    assert np.allclose(backdoor(w, t, 0.0), w)


def test_the_gate_can_only_lower_the_attack():
    rng = np.random.default_rng(1)
    w = unit(rng.normal(size=D))
    raw = rng.normal(size=D)
    t = unit(raw - (raw @ w) * w)
    bad = backdoor(w, t, 0.5)
    for s in (2.0, 6.0):
        a = triggered(bad, w, t, np.random.default_rng(3), s, False)
        b = triggered(bad, w, t, np.random.default_rng(3), s, True)
        assert b <= a
    assert triggered(bad, w, t, np.random.default_rng(3), 6.0, False) > triggered(w, w, t, np.random.default_rng(3), 6.0, False) + 0.5


def test_the_attack_is_reproducible():
    assert run_seed(9001) == run_seed(9001)
    analyse([run_seed(9001)])


def test_the_starting_point_learner_converges_and_with_no_data_returns_the_rule():
    rng = np.random.default_rng(2)
    w = unit(rng.normal(size=D))
    X = rng.normal(size=(400, D))
    y = (X @ w > 0).astype(float)
    assert ridge_logistic(X, y, np.zeros(D), 1.0) @ w > 0.95
    assert np.allclose(start_from(np.zeros((1, D)), np.array([0.5]), w), w)
