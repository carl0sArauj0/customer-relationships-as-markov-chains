import numpy as np
import pytest

from mcm.chains import absorption_metrics, apply_policy, evaluate_ltv


def test_finite_horizon_matches_recursion():
    P = np.array([[0.6, 0.4, 0.0], [0.0, 0.5, 0.5], [0.0, 0.0, 1.0]])
    R = np.array([10.0, 2.0, 0.0])
    d = 0.05
    for T in range(0, 8):
        V_iter = np.zeros(3)
        for t in range(T + 1):
            V_iter = R + (1 / (1 + d)) * (P @ V_iter)
        V_direct = evaluate_ltv(P, R, d, horizon=T)
        assert np.allclose(V_iter, V_direct)


def test_apply_policy_drops_states():
    P = np.array([[0.5, 0.5, 0.0], [0.0, 0.7, 0.3], [0.0, 0.0, 1.0]])
    R = np.array([5.0, -1.0, 0.0])
    mask = np.array([True, False, False])
    P_pi, R_pi = apply_policy(P, R, mask, absorb_idx=2)
    assert np.allclose(P_pi[1], [0.0, 0.0, 1.0])
    assert P_pi[1, 2] == pytest.approx(1.0)
    assert R_pi[1] == pytest.approx(0.0)
    assert np.allclose(P_pi.sum(axis=1), 1.0)


def test_absorption_metrics_simple_chain():
    P = np.array([[0.8, 0.2], [0.0, 1.0]])
    metrics = absorption_metrics(P, np.array([0]), absorb_idx=1)
    assert metrics["expected_periods"][0] == pytest.approx(5.0)
    assert metrics["absorption_probabilities"][0] == pytest.approx(1.0)
