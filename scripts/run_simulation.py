#!/usr/bin/env python3
"""Simula clientes individuales y genera las figuras de la cohorte."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcm.experiments import run_monte_carlo  # noqa: E402
from mcm.paths import ensure_output_dirs  # noqa: E402
from mcm.plots import (  # noqa: E402
    plot_cohort_curves,
    plot_monte_carlo,
    plot_trajectories,
    setup_style,
)


def main() -> None:
    ensure_output_dirs()
    montecarlo = run_monte_carlo()
    setup_style()
    plot_monte_carlo(montecarlo)
    plot_cohort_curves(montecarlo)
    plot_trajectories(montecarlo)

    print("Resumen Monte Carlo")
    print(montecarlo["summary"].to_string(index=False))
    print("\nFiguras en results/figures (f06-f08).")


if __name__ == "__main__":
    main()
