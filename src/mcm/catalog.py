"""Modelo de catálogo con estados (recencia, frecuencia) y optimización de políticas."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

import numpy as np
import pandas as pd

from .chains import Chain, apply_policy, discount_factor, evaluate_ltv
from .paths import RAW_DIR


@dataclass
class PolicyResult:
    """Resultado de evaluar una política de contacto."""

    model: "CatalogModel"
    mask: np.ndarray
    V: np.ndarray
    cutoffs: tuple[int, ...] | None

    @property
    def ltv(self) -> float:
        """LTV esperado del cliente que acaba de comprar, estado (1, 1)."""
        return float(self.V[0])

    @property
    def value_grid(self) -> np.ndarray:
        """Valores ordenados como una matriz recencia x frecuencia."""
        return self.V[: self.model.n_active].reshape(
            self.model.recency_max, self.model.frequency_max
        )

    @property
    def contacted_states(self) -> np.ndarray:
        return np.flatnonzero(self.mask[: self.model.n_active])


@dataclass
class PolicyStep:
    """Un paso del algoritmo de mejora de política."""

    iteration: int
    policy: tuple[int, ...] | None
    ltv: float
    changed_states: int
    max_q_dropped: float
    min_q_contacted: float


@dataclass
class PolicyIterationResult:
    """Trazabilidad y resultado final de la mejora de política."""

    steps: list[PolicyStep] = field(default_factory=list)
    optimal: PolicyResult | None = None
    converged: bool = False

    @property
    def iterations(self) -> int:
        return len(self.steps)

    @property
    def optimal_policy(self) -> tuple[int, ...] | None:
        return self.optimal.cutoffs if self.optimal is not None else None

    @property
    def optimal_ltv(self) -> float:
        return self.optimal.ltv if self.optimal is not None else float("nan")


@dataclass
class CatalogModel:
    """Cadena de Markov para una empresa de catálogo.

    El estado de un cliente activo es ``(r, f)``: recencia (periodos desde la
    última compra) y frecuencia (número de compras acumuladas, con el último
    nivel interpretado como "ese valor o más"). El estado absorbente es el
    ex cliente.

    Convenciones económicas
    -----------------------
    - ``nc``: contribución neta esperada de una compra, en el momento de la
      compra (el paper la sitúa al final del periodo y la incluye en la
      recompensa del estado de recencia 1).
    - ``mailing_cost``: costo de marketing por periodo, pagado a mitad del
      periodo. Su valor presente es ``mailing_cost / sqrt(1 + d)``.
    - ``d``: tasa de descuento por periodo.
    """

    probabilities: np.ndarray | list[list[float]]
    nc: float = 60.0
    mailing_cost: float = 1.0
    d: float = 0.03
    recency_max: int = 24
    frequency_max: int = 5

    def __post_init__(self) -> None:
        self.probabilities = np.asarray(self.probabilities, dtype=float)
        if self.probabilities.shape != (self.recency_max, self.frequency_max):
            raise ValueError(
                "probabilities debe tener forma "
                f"({self.recency_max}, {self.frequency_max}); "
                f"se recibió {self.probabilities.shape}."
            )
        if np.any((self.probabilities < 0.0) | (self.probabilities > 1.0)):
            raise ValueError("Las probabilidades deben estar en [0, 1].")
        if self.nc < 0:
            raise ValueError("nc debe ser no negativo.")
        if self.mailing_cost < 0:
            raise ValueError("mailing_cost debe ser no negativo.")
        if self.recency_max < 1 or self.frequency_max < 1:
            raise ValueError("recency_max y frequency_max deben ser positivos.")

    # ------------------------------------------------------------------
    # Estructura de estados
    # ------------------------------------------------------------------
    @property
    def n_active(self) -> int:
        return self.recency_max * self.frequency_max

    @property
    def n_states(self) -> int:
        return self.n_active + 1

    @property
    def absorb_idx(self) -> int:
        return self.n_active

    @property
    def gamma(self) -> float:
        return discount_factor(self.d)

    @property
    def marketing_pv(self) -> float:
        return self.mailing_cost / np.sqrt(1.0 + self.d)

    def state_index(self, recency: int, frequency: int) -> int:
        if not 1 <= recency <= self.recency_max:
            raise ValueError("recencia fuera de rango.")
        if not 1 <= frequency <= self.frequency_max:
            raise ValueError("frecuencia fuera de rango.")
        return (recency - 1) * self.frequency_max + (frequency - 1)

    def state_tuple(self, index: int) -> tuple[int, int] | str:
        if index == self.absorb_idx:
            return "former"
        r, f = divmod(index, self.frequency_max)
        return r + 1, f + 1

    @property
    def states(self) -> tuple[object, ...]:
        active = [
            (r, f)
            for r in range(1, self.recency_max + 1)
            for f in range(1, self.frequency_max + 1)
        ]
        return tuple(active) + ("former",)

    def contact_chain(self) -> Chain:
        """Cadena con la acción "contactar" en todos los estados activos."""
        n = self.n_states
        P = np.zeros((n, n), dtype=float)
        R = np.zeros(n, dtype=float)
        p = self.probabilities
        m = self.marketing_pv

        for r in range(1, self.recency_max + 1):
            for f in range(1, self.frequency_max + 1):
                i = self.state_index(r, f)
                pr = p[r - 1, f - 1]
                next_f = min(f + 1, self.frequency_max)
                P[i, self.state_index(1, next_f)] += pr
                if r < self.recency_max:
                    P[i, self.state_index(r + 1, f)] += 1.0 - pr
                else:
                    P[i, self.absorb_idx] += 1.0 - pr
                R[i] = self.nc - m if r == 1 else -m

        P[self.absorb_idx, self.absorb_idx] = 1.0
        R[self.absorb_idx] = 0.0
        return Chain(P=P, R=R, states=self.states, absorb_idx=self.absorb_idx, name="catalogo")

    # ------------------------------------------------------------------
    # Políticas de corte
    # ------------------------------------------------------------------
    def cutoffs_to_mask(self, cutoffs: Iterable[int]) -> np.ndarray:
        """Convierte cortes por frecuencia en una máscara booleana de contacto."""
        cutoffs = tuple(int(c) for c in cutoffs)
        if len(cutoffs) != self.frequency_max:
            raise ValueError(f"Se requieren {self.frequency_max} cortes.")
        if any(c < 0 or c > self.recency_max for c in cutoffs):
            raise ValueError("Cada corte debe estar entre 0 y recency_max.")
        mask = np.zeros(self.n_states, dtype=bool)
        for f, cutoff in enumerate(cutoffs, start=1):
            for r in range(1, cutoff + 1):
                mask[self.state_index(r, f)] = True
        return mask

    def mask_to_cutoffs(self, mask: np.ndarray) -> tuple[int, ...] | None:
        """Devuelve los cortes si la máscara es una política de corte monótona."""
        mask = np.asarray(mask, dtype=bool)
        if mask.shape == (self.n_states,):
            mask_active = mask[: self.n_active]
        elif mask.shape == (self.n_active,):
            mask_active = mask
        else:
            raise ValueError("La máscara tiene un tamaño incompatible.")
        if not np.allclose(mask_active, mask_active.astype(bool)):
            raise ValueError("La máscara debe ser booleana.")
        grid = mask_active.reshape(self.recency_max, self.frequency_max)
        cutoffs: list[int] = []
        for f in range(self.frequency_max):
            column = grid[:, f]
            if not column.any():
                cutoffs.append(0)
                continue
            cutoff = int(np.flatnonzero(column)[-1]) + 1
            if not column[:cutoff].all():
                return None
            cutoffs.append(cutoff)
        return tuple(cutoffs)

    def is_cutoff_policy(self, mask: np.ndarray) -> bool:
        return self.mask_to_cutoffs(mask) is not None

    # ------------------------------------------------------------------
    # Evaluación y optimización
    # ------------------------------------------------------------------
    def evaluate_policy(self, policy: Iterable[int] | np.ndarray) -> PolicyResult:
        """Evalúa una política dada por cortes ``(c_1, ..., c_F)`` o por máscara."""
        if isinstance(policy, np.ndarray):
            if policy.shape == (self.n_active,):
                mask = np.zeros(self.n_states, dtype=bool)
                mask[: self.n_active] = policy.astype(bool)
            elif policy.shape == (self.n_states,):
                mask = policy.astype(bool)
            else:
                raise ValueError("Máscara de tamaño incompatible.")
            cutoffs = self.mask_to_cutoffs(mask)
        else:
            cutoffs = tuple(int(c) for c in policy)
            mask = self.cutoffs_to_mask(cutoffs)

        chain = self.contact_chain()
        P_pi, R_pi = apply_policy(chain.P, chain.R, mask, chain.absorb_idx)
        V = evaluate_ltv(P_pi, R_pi, self.d, horizon=None)
        return PolicyResult(model=self, mask=mask, V=V, cutoffs=cutoffs)

    def policy_iteration(
        self,
        start_cutoffs: Iterable[int] | None = None,
        tol: float = 1e-3,
        max_iter: int = 100,
    ) -> PolicyIterationResult:
        """Mejora iterativa de la política de contacto (Howard / policy iteration).

        En cada iteración se evalúa la política actual y, para cada estado
        activo, se compara el valor de contactar (recompensa inmediata más
        valor descontado de los estados sucesores) con el de abandonar (0).
        Se contacta si el valor de contactar supera ``tol``. El umbral evita
        decisiones basadas en diferencias menores que la precisión de la tabla
        de probabilidades publicada (tres decimales).
        """
        if tol < 0:
            raise ValueError("tol debe ser no negativo.")
        if start_cutoffs is None:
            start_cutoffs = (self.recency_max,) * self.frequency_max

        mask = self.cutoffs_to_mask(start_cutoffs)
        chain = self.contact_chain()
        result = PolicyIterationResult()

        for iteration in range(max_iter):
            current = self.evaluate_policy(mask)
            Q = chain.R[: self.n_active] + self.gamma * (
                chain.P[: self.n_active, :] @ current.V
            )
            mask_active = mask[: self.n_active]
            new_active = Q > tol
            changed = int(np.sum(new_active != mask_active))

            dropped_q = Q[~mask_active]
            contacted_q = Q[mask_active]
            result.steps.append(
                PolicyStep(
                    iteration=iteration,
                    policy=current.cutoffs,
                    ltv=current.ltv,
                    changed_states=changed,
                    max_q_dropped=float(dropped_q.max()) if dropped_q.size else float("-inf"),
                    min_q_contacted=float(contacted_q.min()) if contacted_q.size else float("inf"),
                )
            )
            if changed == 0:
                result.converged = True
                break

            new_mask = np.zeros(self.n_states, dtype=bool)
            new_mask[: self.n_active] = new_active
            mask = new_mask

        result.optimal = self.evaluate_policy(mask)
        if result.optimal.cutoffs is None:
            # Si la política óptima no es monótona, se reporta igualmente la
            # máscara; las políticas de corte siguen siendo la referencia.
            pass
        return result

    # ------------------------------------------------------------------
    # Métricas analíticas de la política
    # ------------------------------------------------------------------
    def policy_metrics(self, result: PolicyResult) -> dict[str, float]:
        """Vida activa y compras esperadas bajo una política."""
        chain = self.contact_chain()
        contacted = result.contacted_states
        if contacted.size == 0 or 0 not in contacted:
            return {
                "expected_active_periods": 0.0,
                "expected_future_purchases": 0.0,
                "expected_total_purchases": 0.0,
                "absorption_probability": 0.0,
                "probability_no_repurchase": 1.0,
            }

        Q = chain.P[np.ix_(contacted, contacted)]
        N = np.linalg.inv(np.eye(len(contacted)) - Q)
        visits = N[0]
        p_flat = self.probabilities.reshape(-1)
        expected_future = float(visits @ p_flat[contacted])
        expected_periods = float(visits.sum())
        return {
            "expected_active_periods": expected_periods,
            "expected_future_purchases": expected_future,
            "expected_total_purchases": 1.0 + expected_future,
            "absorption_probability": float(visits @ (1.0 - Q.sum(axis=1))),
            "probability_no_repurchase": self.no_repurchase_probability(result),
        }

    def no_repurchase_probability(self, result: PolicyResult) -> float:
        """Probabilidad de no volver a comprar antes de que la política corte.

        Si no hay compras, la frecuencia se queda en 1 y la recencia avanza
        desde 1 hasta el corte de la frecuencia 1. Por eso la probabilidad es
        el producto de ``1 - p_{r,1}`` para ``r = 1, ..., c_1``.
        """
        if result.cutoffs is None:
            return float("nan")
        cutoff = int(result.cutoffs[0])
        if cutoff <= 0:
            return 1.0
        return float(np.prod(1.0 - self.probabilities[:cutoff, 0]))

    def survival_and_purchases(
        self,
        result: PolicyResult,
        periods: int = 40,
    ) -> pd.DataFrame:
        """Curvas exactas de supervivencia y compras por periodo de una cohorte."""
        chain = self.contact_chain()
        P_pi, _ = apply_policy(chain.P, chain.R, result.mask, chain.absorb_idx)
        contacted = result.mask[: self.n_active]
        p_flat = self.probabilities.reshape(-1)

        dist = np.zeros(self.n_states, dtype=float)
        dist[0] = 1.0
        rows: list[dict[str, float | int]] = []
        for t in range(periods):
            active_dist = dist[: self.n_active]
            rows.append(
                {
                    "periodo": t,
                    "supervivencia": float(active_dist[contacted].sum()),
                    "compras_por_cliente": float(active_dist[contacted] @ p_flat[contacted]),
                }
            )
            dist = dist @ P_pi
        return pd.DataFrame(rows)


def load_probabilities(path: str | Path | None = None) -> np.ndarray:
    """Carga la tabla de probabilidades de recompra en formato ancho."""
    path = Path(path) if path is not None else RAW_DIR / "probabilidades_recompra.csv"
    df = pd.read_csv(path)
    expected = ["recency", "f1", "f2", "f3", "f4", "f5"]
    if list(df.columns) != expected:
        raise ValueError(f"Columnas esperadas {expected}; se encontraron {list(df.columns)}.")
    if len(df) != 24:
        raise ValueError("La tabla debe tener 24 recencias.")
    p = df[["f1", "f2", "f3", "f4", "f5"]].to_numpy(dtype=float)
    if np.any((p < 0.0) | (p > 1.0)):
        raise ValueError("Las probabilidades deben estar en [0, 1].")
    return p


def default_model(
    nc: float = 60.0,
    mailing_cost: float = 1.0,
    d: float = 0.03,
) -> CatalogModel:
    """Modelo del caso base del paper (empresa de catálogo)."""
    return CatalogModel(
        probabilities=load_probabilities(),
        nc=nc,
        mailing_cost=mailing_cost,
        d=d,
    )
