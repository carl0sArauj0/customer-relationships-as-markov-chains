"""Núcleo de cadenas de Markov: valor presente, políticas y métricas de absorción."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np


@dataclass(frozen=True)
class Chain:
    """Cadena de Markov finita con recompensas asociadas a cada estado.

    Attributes
    ----------
    P:
        Matriz de transición de un paso, de tamaño ``n x n``. Cada fila suma 1.
    R:
        Vector de recompensas (en unidades monetarias) asociado a cada estado.
    states:
        Etiqueta legible de cada estado, en el mismo orden de ``P`` y ``R``.
    absorb_idx:
        Índice del estado absorbente ("ex cliente").
    name:
        Nombre descriptivo de la cadena.
    """

    P: np.ndarray
    R: np.ndarray
    states: tuple[Any, ...]
    absorb_idx: int
    name: str = ""

    def __post_init__(self) -> None:
        P = np.asarray(self.P, dtype=float)
        R = np.asarray(self.R, dtype=float)
        object.__setattr__(self, "P", P)
        object.__setattr__(self, "R", R)

        if P.ndim != 2 or P.shape[0] != P.shape[1]:
            raise ValueError("P debe ser una matriz cuadrada.")
        if R.shape != (P.shape[0],):
            raise ValueError("R debe tener una entrada por estado.")
        if len(self.states) != P.shape[0]:
            raise ValueError("states debe tener una etiqueta por estado.")
        if not 0 <= self.absorb_idx < P.shape[0]:
            raise ValueError("absorb_idx fuera de rango.")
        if not np.allclose(P.sum(axis=1), 1.0, atol=1e-10):
            raise ValueError("Cada fila de P debe sumar 1.")
        if np.any(P < -1e-12):
            raise ValueError("P no puede tener probabilidades negativas.")
        if not np.isclose(P[self.absorb_idx, self.absorb_idx], 1.0):
            raise ValueError("El estado absorbente debe tener probabilidad 1 de quedarse.")

    @property
    def n_states(self) -> int:
        return self.P.shape[0]


def discount_factor(d: float) -> float:
    """Factor de descuento de un periodo, ``1 / (1 + d)``."""
    if d <= -1:
        raise ValueError("La tasa de descuento debe ser mayor que -1.")
    return 1.0 / (1.0 + d)


def evaluate_ltv(
    P: np.ndarray,
    R: np.ndarray,
    d: float,
    horizon: int | None = None,
) -> np.ndarray:
    """Calcula el valor presente esperado para cada estado inicial.

    Parameters
    ----------
    P, R:
        Matriz de transición y vector de recompensas.
    d:
        Tasa de descuento por periodo.
    horizon:
        Si es ``None``, usa el horizonte infinito:
        ``V = (I - gamma * P)^{-1} R``. Si es un entero ``T``, usa
        ``V_T = sum_{t=0}^{T} gamma^t P^t R`` (T + 1 periodos, incluyendo
        la recompensa en t = 0). Esta convención reproduce el ejemplo del
        paper con T = 4.

    Returns
    -------
    np.ndarray
        Vector de valores esperados, uno por estado inicial.
    """
    P = np.asarray(P, dtype=float)
    R = np.asarray(R, dtype=float)
    if P.ndim != 2 or P.shape[0] != P.shape[1]:
        raise ValueError("P debe ser una matriz cuadrada.")
    if R.shape != (P.shape[0],):
        raise ValueError("R debe tener una entrada por estado.")
    if horizon is not None and horizon < 0:
        raise ValueError("horizon debe ser no negativo.")

    gamma = discount_factor(d)
    if horizon is None:
        A = np.eye(P.shape[0]) - gamma * P
        try:
            return np.linalg.solve(A, R)
        except np.linalg.LinAlgError as exc:  # pragma: no cover - defensivo
            raise ValueError(
                "El sistema (I - gamma P) es singular; revise la cadena y la tasa de descuento."
            ) from exc

    V = np.zeros(P.shape[0], dtype=float)
    power = np.eye(P.shape[0])
    for t in range(horizon + 1):
        V += (gamma**t) * (power @ R)
        power = power @ P
    return V


def apply_policy(
    P: np.ndarray,
    R: np.ndarray,
    contact_mask: np.ndarray,
    absorb_idx: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Modifica la cadena para una política de contacto binaria.

    En los estados donde no se contacta al cliente, la relación termina: la
    fila transita al estado absorbente con probabilidad 1 y la recompensa es 0.
    Esto sigue la convención del paper (Pfeifer & Carraway, 2000).
    """
    P = np.asarray(P, dtype=float)
    R = np.asarray(R, dtype=float)
    mask = np.asarray(contact_mask, dtype=bool)
    if mask.shape != (P.shape[0],):
        raise ValueError("contact_mask debe tener una entrada por estado.")

    P_pi = P.copy()
    R_pi = R.copy()
    dropped = np.flatnonzero(~mask)
    P_pi[dropped, :] = 0.0
    P_pi[dropped, absorb_idx] = 1.0
    R_pi[dropped] = 0.0
    return P_pi, R_pi


def absorption_metrics(
    P: np.ndarray,
    transient_idx: np.ndarray,
    absorb_idx: int,
) -> dict[str, np.ndarray]:
    """Métricas exactas de una cadena absorbente.

    Para los estados transitorios indicados calcula la matriz fundamental
    ``N = (I - Q)^{-1}``, el número esperado de periodos hasta la absorción y
    la distribución de probabilidad del estado absorbente.
    """
    P = np.asarray(P, dtype=float)
    transient_idx = np.asarray(transient_idx, dtype=int)
    Q = P[np.ix_(transient_idx, transient_idx)]
    R_abs = P[np.ix_(transient_idx, [absorb_idx])]
    N = np.linalg.inv(np.eye(len(transient_idx)) - Q)
    return {
        "fundamental": N,
        "expected_periods": N.sum(axis=1),
        "absorption_probabilities": (N @ R_abs).ravel(),
    }
