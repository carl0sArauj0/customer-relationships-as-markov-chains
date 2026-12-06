import numpy as np
import pytest

from mcm.catalog import default_model
from mcm.simulation import simulate_customers


@pytest.fixture(scope="module")
def setup():
    model = default_model(mailing_cost=2.0)
    optimal = model.policy_iteration()
    simulation = simulate_customers(
        model, optimal.optimal, n_customers=20_000, seed=2026, store_paths=5
    )
    return model, optimal, simulation


def test_simulation_mean_matches_analytic(setup):
    model, optimal, simulation = setup
    analytic = optimal.optimal_ltv
    se = simulation.pv.std(ddof=1) / np.sqrt(len(simulation.pv))
    assert abs(simulation.pv.mean() - analytic) < 4 * se


def test_simulation_purchases_and_lifetime(setup):
    model, optimal, simulation = setup
    metrics = model.policy_metrics(optimal.optimal)
    assert simulation.purchases.mean() == pytest.approx(
        metrics["expected_total_purchases"], abs=0.08
    )
    assert simulation.lifetime.mean() == pytest.approx(
        metrics["expected_active_periods"], abs=0.35
    )


def test_paths_shape_and_values(setup):
    model, _, simulation = setup
    assert simulation.paths is not None
    assert simulation.paths.shape == (5, 300)
    valid = simulation.paths[simulation.paths >= 0]
    assert np.all(valid <= model.absorb_idx)


def test_reproducibility(setup):
    model, optimal, simulation = setup
    again = simulate_customers(model, optimal.optimal, n_customers=500, seed=2026)
    first = simulate_customers(model, optimal.optimal, n_customers=500, seed=2026)
    assert np.allclose(again.pv, first.pv)
