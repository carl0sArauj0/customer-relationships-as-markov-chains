import numpy as np
import pytest

from mcm.catalog import CatalogModel, default_model, load_probabilities


@pytest.fixture(scope="module")
def model2():
    return default_model(mailing_cost=2.0)


def test_probability_table_shape_and_range():
    p = load_probabilities()
    assert p.shape == (24, 5)
    assert np.all((p >= 0) & (p <= 1))


def test_chain_is_stochastic_and_absorbing(model2):
    chain = model2.contact_chain()
    assert np.allclose(chain.P.sum(axis=1), 1.0)
    assert chain.P[chain.absorb_idx, chain.absorb_idx] == pytest.approx(1.0)
    assert model2.state_tuple(0) == (1, 1)
    assert model2.state_tuple(model2.absorb_idx) == "former"


def test_current_policy_matches_paper(model2):
    current = model2.evaluate_policy((24, 24, 24, 24, 24))
    assert current.ltv == pytest.approx(69.470, abs=0.2)


def test_paper_policies_match_within_rounding(model2):
    assert model2.evaluate_policy((3, 6, 9, 12, 14)).ltv == pytest.approx(71.487, abs=0.2)
    assert model2.evaluate_policy((8, 12, 15, 16, 17)).ltv == pytest.approx(74.519, abs=0.2)
    assert model2.evaluate_policy((9, 12, 15, 16, 17)).ltv == pytest.approx(74.523, abs=0.2)


def test_policy_iteration_finds_paper_optimum(model2):
    result = model2.policy_iteration()
    assert result.converged
    assert result.optimal_policy == (9, 12, 15, 16, 17)
    assert result.optimal_ltv == pytest.approx(74.523, abs=0.2)
    assert result.optimal_ltv >= model2.evaluate_policy((24,) * 5).ltv


def test_optimal_at_low_cost_is_conservative():
    model = default_model(mailing_cost=1.0)
    result = model.policy_iteration()
    assert result.optimal_policy == (23, 24, 24, 24, 24)


def test_mask_and_cutoffs_roundtrip(model2):
    cutoffs = (9, 12, 15, 16, 17)
    mask = model2.cutoffs_to_mask(cutoffs)
    assert model2.mask_to_cutoffs(mask) == cutoffs
    assert model2.evaluate_policy(mask).ltv == pytest.approx(
        model2.evaluate_policy(cutoffs).ltv
    )


def test_policy_metrics_are_finite(model2):
    result = model2.policy_iteration()
    metrics = model2.policy_metrics(result.optimal)
    assert metrics["expected_active_periods"] > 0
    assert metrics["expected_total_purchases"] > 1
    assert metrics["absorption_probability"] == pytest.approx(1.0, abs=1e-9)


def test_value_grid_shape(model2):
    result = model2.evaluate_policy((9, 12, 15, 16, 17))
    assert result.value_grid.shape == (24, 5)
    assert result.value_grid[0, 0] == pytest.approx(result.ltv)


def test_no_repurchase_probability(model2):
    result = model2.policy_iteration()
    probability = model2.no_repurchase_probability(result.optimal)
    assert probability == pytest.approx(0.636281, abs=1e-6)
    assert model2.policy_metrics(result.optimal)["probability_no_repurchase"] == pytest.approx(
        probability
    )
