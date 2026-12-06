"""Modelo de recencia puro (ejemplo Jane Doe del paper)."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np

from .chains import Chain, apply_policy, evaluate_ltv


@dataclass
class RecencyModel:
    """Cadena de Markov donde el estado es la recencia del cliente.

    ``probabilities[i]`` es la probabilidad de compra de un cliente con
    recencia ``i + 1``. Al comprar vuelve a recencia 1; si no compra avanza a
    la siguiente recencia y, al superar la última, pasa a "ex cliente".
    """

    probabilities: tuple[float, ...] | list[float]
    nc: float = 40.0
    marketing_pv: float = 4.0
    d: float = 0.20

    def __post_init__(self) -> None:
        self.probabilities = tuple(float(p) for p in self.probabilities)
        if not self.probabilities:
            raise ValueError("Se requiere al menos una probabilidad.")
        if any(not 0.0 <= p <= 1.0 for p in self.probabilities):
            raise ValueError("Las probabilidades deben estar en [0, 1].")
        if self.nc < 0:
            raise ValueError("nc debe ser no negativo.")
        if self.marketing_pv < 0:
            raise ValueError("marketing_pv debe ser no negativo.")

    @property
    def n_active(self) -> int:
        return len(self.probabilities)

    @property
    def n_states(self) -> int:
        return self.n_active + 1

    @property
    def absorb_idx(self) -> int:
        return self.n_active

    @property
    def states(self) -> tuple[object, ...]:
        return tuple(range(1, self.n_active + 1)) + ("former",)

    def chain(self) -> Chain:
        """Construye la cadena de Markov con recompensas."""
        n = self.n_states
        P = np.zeros((n, n), dtype=float)
        R = np.zeros(n, dtype=float)

        for i, p in enumerate(self.probabilities):
            P[i, 0] = p
            if i < self.n_active - 1:
                P[i, i + 1] = 1.0 - p
            else:
                P[i, self.absorb_idx] = 1.0 - p
            R[i] = self.nc - self.marketing_pv if i == 0 else -self.marketing_pv

        P[self.absorb_idx, self.absorb_idx] = 1.0
        R[self.absorb_idx] = 0.0
        return Chain(P=P, R=R, states=self.states, absorb_idx=self.absorb_idx, name="recencia")

    def ltv(self, horizon: int | None = None) -> np.ndarray:
        """Valor esperado para cada recencia inicial."""
        chain = self.chain()
        return evaluate_ltv(chain.P, chain.R, self.d, horizon=horizon)

    def cutoff_policy(self, cutoff: int, horizon: int | None = None) -> np.ndarray:
        """Evalúa la política de contactar solo si ``recencia <= cutoff``."""
        if not 0 <= cutoff <= self.n_active:
            raise ValueError("cutoff fuera de rango.")
        chain = self.chain()
        mask = np.zeros(self.n_states, dtype=bool)
        mask[:cutoff] = True
        P_pi, R_pi = apply_policy(chain.P, chain.R, mask, chain.absorb_idx)
        return evaluate_ltv(P_pi, R_pi, self.d, horizon=horizon)

    def value_table(self, horizons: list[int] | tuple[int, ...]) -> list[dict[str, float | int]]:
        """Tabla de valores por horizonte y por recencia inicial."""
        rows: list[dict[str, float | int]] = []
        for h in horizons:
            V = self.ltv(horizon=h)
            row: dict[str, float | int] = {"horizonte": h}
            row.update({f"r={r}": float(V[r - 1]) for r in range(1, self.n_active + 1)})
            rows.append(row)
        V_inf = self.ltv(horizon=None)
        row_inf: dict[str, float | int] = {"horizonte": "infinito"}
        row_inf.update({f"r={r}": float(V_inf[r - 1]) for r in range(1, self.n_active + 1)})
        rows.append(row_inf)
        return rows


def jane_doe_model() -> RecencyModel:
    """Parámetros del ejemplo Jane Doe del paper: d=0.2, NC=40, M=4."""
    return RecencyModel(
        probabilities=(0.30, 0.20, 0.15, 0.05),
        nc=40.0,
        marketing_pv=4.0,
        d=0.20,
    )
