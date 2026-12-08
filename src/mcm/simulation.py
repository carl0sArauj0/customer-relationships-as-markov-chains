"""Simulación Monte Carlo de clientes individuales bajo una política de contacto."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .catalog import CatalogModel, PolicyResult


@dataclass
class SimulationResult:
    """Resultados de simular una cohorte de clientes."""

    pv: np.ndarray
    purchases: np.ndarray
    lifetime: np.ndarray
    active_fraction: np.ndarray
    purchases_by_period: np.ndarray
    paths: np.ndarray | None
    n_customers: int
    seed: int
    policy: tuple[int, ...] | None

    def summary(
        self,
        analytic_ltv: float | None = None,
        analytic_purchases: float | None = None,
        analytic_lifetime: float | None = None,
    ) -> dict[str, float | int | str | None]:
        """Resumen numérico de la simulación y comparación con la solución exacta."""
        pv = self.pv
        out: dict[str, float | int | str | None] = {
            "n_clientes": self.n_customers,
            "semilla": self.seed,
            "politica": str(self.policy) if self.policy is not None else "mascara",
            "ltv_medio": float(pv.mean()),
            "ltv_desv_estandar": float(pv.std(ddof=1)),
            "ltv_error_estandar": float(pv.std(ddof=1) / np.sqrt(len(pv))),
            "ltv_mediano": float(np.median(pv)),
            "ltv_p05": float(np.quantile(pv, 0.05)),
            "ltv_p25": float(np.quantile(pv, 0.25)),
            "ltv_p75": float(np.quantile(pv, 0.75)),
            "ltv_p95": float(np.quantile(pv, 0.95)),
            "ltv_minimo": float(pv.min()),
            "ltv_maximo": float(pv.max()),
            "proporcion_ltv_no_positivo": float(np.mean(pv <= 0.0)),
            "proporcion_sin_recompra": float(np.mean(self.purchases <= 1.0 + 1e-12)),
            "compras_medias": float(self.purchases.mean()),
            "vida_activa_media": float(self.lifetime.mean()),
        }
        if analytic_ltv is not None:
            diff = out["ltv_medio"] - analytic_ltv
            se = out["ltv_error_estandar"]
            out.update(
                {
                    "ltv_analitico": float(analytic_ltv),
                    "diferencia_ltv": float(diff),
                    "z_ltv": float(diff / se) if se > 0 else float("nan"),
                }
            )
        if analytic_purchases is not None:
            out["compras_analiticas"] = float(analytic_purchases)
            out["diferencia_compras"] = float(out["compras_medias"] - analytic_purchases)
        if analytic_lifetime is not None:
            out["vida_activa_analitica"] = float(analytic_lifetime)
            out["diferencia_vida_activa"] = float(
                out["vida_activa_media"] - analytic_lifetime
            )
        return out


def _prepare_transition_arrays(model: CatalogModel) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Vectoriza los sucesores de compra/no compra para todos los estados."""
    n = model.n_states
    purchase_next = np.full(n, model.absorb_idx, dtype=int)
    no_purchase_next = np.full(n, model.absorb_idx, dtype=int)
    p_flat = model.probabilities.reshape(-1)

    for r in range(1, model.recency_max + 1):
        for f in range(1, model.frequency_max + 1):
            i = model.state_index(r, f)
            purchase_next[i] = model.state_index(1, min(f + 1, model.frequency_max))
            no_purchase_next[i] = (
                model.state_index(r + 1, f)
                if r < model.recency_max
                else model.absorb_idx
            )
    return purchase_next, no_purchase_next, p_flat


def simulate_customers(
    model: CatalogModel,
    policy: PolicyResult | tuple[int, ...] | np.ndarray,
    n_customers: int = 20_000,
    max_periods: int = 300,
    seed: int = 2026,
    store_paths: int = 0,
) -> SimulationResult:
    """Simula trayectorias individuales y calcula el valor presente por cliente.

    Cada cliente comienza en el estado ``(1, 1)``, es decir, acaba de realizar
    su primera compra. La recompensa en cada periodo sigue la convención del
    modelo analítico: ``NC - M`` si está en recencia 1, ``-M`` si está activo
    en otra recencia y 0 si la política decide no contactarlo.
    """
    if n_customers <= 0:
        raise ValueError("n_customers debe ser positivo.")
    if max_periods <= 0:
        raise ValueError("max_periods debe ser positivo.")
    if not 0 <= store_paths <= n_customers:
        raise ValueError("store_paths debe estar entre 0 y n_customers.")

    if isinstance(policy, PolicyResult):
        mask = policy.mask
        cutoffs = policy.cutoffs
    elif isinstance(policy, np.ndarray):
        if policy.shape == (model.n_active,):
            mask = np.zeros(model.n_states, dtype=bool)
            mask[: model.n_active] = policy.astype(bool)
        elif policy.shape == (model.n_states,):
            mask = policy.astype(bool)
        else:
            raise ValueError("Máscara de tamaño incompatible.")
        cutoffs = model.mask_to_cutoffs(mask)
    else:
        cutoffs = tuple(int(c) for c in policy)
        mask = model.cutoffs_to_mask(cutoffs)

    rng = np.random.default_rng(seed)
    purchase_next, no_purchase_next, p_flat = _prepare_transition_arrays(model)
    n = model.n_states

    recency = np.repeat(np.arange(1, model.recency_max + 1), model.frequency_max)
    frequency = np.tile(np.arange(1, model.frequency_max + 1), model.recency_max)
    del frequency  # solo se usa para construir los sucesores

    state = np.zeros(n_customers, dtype=int)  # (1, 1) -> índice 0
    alive = np.ones(n_customers, dtype=bool)
    pv = np.zeros(n_customers, dtype=float)
    purchases = np.ones(n_customers, dtype=float)  # compra inicial
    lifetime = np.zeros(n_customers, dtype=float)
    active_fraction = np.zeros(max_periods, dtype=float)
    purchases_by_period = np.zeros(max_periods, dtype=float)
    paths = (
        np.full((store_paths, max_periods), -1, dtype=int) if store_paths > 0 else None
    )

    m = model.marketing_pv
    gamma = model.gamma

    for t in range(max_periods):
        if not alive.any():
            break
        active_fraction[t] = alive.mean()
        if paths is not None:
            paths[:store_paths, t] = np.where(alive[:store_paths], state[:store_paths], -1)

        contacted = alive & mask[state]
        if not contacted.any():
            break

        reward = np.where(
            contacted,
            np.where(recency[np.minimum(state, model.n_active - 1)] == 1, model.nc - m, -m),
            0.0,
        )
        pv += (gamma**t) * reward
        lifetime += contacted

        p_state = np.where(
            state < model.n_active, p_flat[np.minimum(state, model.n_active - 1)], 0.0
        )
        buy = contacted & (rng.random(n_customers) < p_state)
        purchases += buy
        purchases_by_period[t] = buy.mean()

        next_state = state.copy()
        safe_state = np.minimum(state, model.n_active - 1)
        next_state[contacted] = np.where(
            buy[contacted],
            purchase_next[safe_state[contacted]],
            no_purchase_next[safe_state[contacted]],
        )
        alive = contacted & (next_state != model.absorb_idx) & mask[next_state]
        state = next_state

    return SimulationResult(
        pv=pv,
        purchases=purchases,
        lifetime=lifetime,
        active_fraction=active_fraction,
        purchases_by_period=purchases_by_period,
        paths=paths,
        n_customers=n_customers,
        seed=seed,
        policy=cutoffs,
    )
