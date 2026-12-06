#!/usr/bin/env python3
"""Ejecuta los experimentos de políticas, sensibilidad y recompra."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcm.experiments import run_policy_experiments  # noqa: E402
from mcm.paths import ensure_output_dirs  # noqa: E402
from mcm.plots import (  # noqa: E402
    plot_cost_sweep,
    plot_policy_comparison,
    plot_policy_iteration,
    plot_repurchase,
    plot_sensitivity,
    plot_surface_html,
    plot_value_heatmap,
    setup_style,
)


def main() -> None:
    ensure_output_dirs()
    policies = run_policy_experiments()
    setup_style()
    plot_value_heatmap(policies)
    plot_policy_iteration(policies)
    plot_cost_sweep(policies)
    plot_policy_comparison(policies)
    plot_sensitivity(policies)
    plot_repurchase(policies)
    plot_surface_html(policies)

    print("Resultados de políticas")
    print(
        policies["cost_sweep"][
            ["costo_marketing", "ltv_actual", "ltv_optimo", "ganancia", "cortes"]
        ].to_string(index=False)
    )
    print("\nComparación de políticas (M=$2)")
    print(
        policies["comparison"][
            ["politica", "ltv", "ganancia_vs_actual", "ganancia_pct"]
        ].to_string(index=False)
    )
    print("\nFiguras en results/figures (f02-f05, f09-f11).")


if __name__ == "__main__":
    main()
