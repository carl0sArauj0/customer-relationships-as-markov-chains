#!/usr/bin/env python3
"""Ejecuta el pipeline completo: tablas, figuras y resumen numérico."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcm.experiments import (  # noqa: E402
    run_monte_carlo,
    run_policy_experiments,
    run_reproduction,
    write_summary_json,
)
from mcm.paths import ensure_output_dirs  # noqa: E402
from mcm.plots import build_all_figures  # noqa: E402


def main() -> None:
    ensure_output_dirs()

    print("[1/3] Reproduciendo los ejemplos del paper...")
    reproduction = run_reproduction()
    validation = reproduction["validation"]
    print(
        "      error absoluto máximo de validación: "
        f"${validation['diferencia_abs'].max():.4f}"
    )

    print("[2/3] Ejecutando barridos y optimización de políticas...")
    policies = run_policy_experiments()
    print(
        "      LTV actual (M=$2): "
        f"${policies['current_m2'].ltv:,.2f} | "
        f"LTV óptimo: ${policies['optimal_m2'].optimal_ltv:,.2f} | "
        f"política: {policies['optimal_m2'].optimal_policy}"
    )

    print("[3/3] Simulando clientes individuales...")
    montecarlo = run_monte_carlo()
    summary = montecarlo["summary_dict"]
    print(
        "      LTV medio simulado: "
        f"${summary['ltv_medio']:,.2f} (analítico ${summary['ltv_analitico']:,.2f}, "
        f"z = {summary['z_ltv']:.2f})"
    )

    print("Generando figuras...")
    figures = build_all_figures(reproduction, policies, montecarlo)
    for key, value in figures.items():
        path = value["png"] if isinstance(value, dict) else value
        print(f"      {key}: {path.relative_to(Path.cwd()) if path.is_relative_to(Path.cwd()) else path}")

    summary_path = write_summary_json(reproduction, policies, montecarlo)
    print(f"Resumen numérico: {summary_path}")
    print("Listo. Resultados en results/tables y results/figures.")


if __name__ == "__main__":
    main()
