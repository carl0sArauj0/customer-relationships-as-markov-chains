import numpy as np
import pytest

from mcm.recency import jane_doe_model


@pytest.fixture(scope="module")
def model():
    return jane_doe_model()


def test_infinite_horizon_matches_paper(model):
    V = model.ltv()
    paper = np.array([52.320, 5.554, 1.251, -1.820, 0.0])
    assert np.allclose(V, paper, atol=0.01)


def test_finite_horizon_t4_matches_paper(model):
    V = model.ltv(horizon=4)
    paper = np.array([50.115, 4.220, 0.592, -1.980, 0.0])
    assert np.allclose(V, paper, atol=0.01)


def test_cutoff_at_recency_4_matches_paper(model):
    V = model.cutoff_policy(3)
    paper = np.array([53.149, 6.621, 2.644, 0.0, 0.0])
    assert np.allclose(V, paper, atol=0.01)


def test_value_table_has_infinite_row(model):
    table = model.value_table([0, 1, 4])
    assert table[-1]["horizonte"] == "infinito"
    assert len(table) == 4
