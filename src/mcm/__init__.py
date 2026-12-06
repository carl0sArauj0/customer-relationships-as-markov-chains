"""Herramientas para modelar relaciones cliente-empresa como cadenas de Markov."""

from __future__ import annotations

from .catalog import (
    CatalogModel,
    PolicyIterationResult,
    PolicyResult,
    default_model,
    load_probabilities,
)
from .chains import Chain, absorption_metrics, apply_policy, discount_factor, evaluate_ltv
from .recency import RecencyModel, jane_doe_model
from .simulation import SimulationResult, simulate_customers

__version__ = "0.1.0"

__all__ = [
    "CatalogModel",
    "Chain",
    "PolicyIterationResult",
    "PolicyResult",
    "RecencyModel",
    "SimulationResult",
    "absorption_metrics",
    "apply_policy",
    "default_model",
    "discount_factor",
    "evaluate_ltv",
    "jane_doe_model",
    "load_probabilities",
    "simulate_customers",
]
