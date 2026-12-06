#!/usr/bin/env python3
"""Reproduce los ejemplos del paper y guarda la tabla de validación."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from mcm.experiments import run_reproduction  # noqa: E402
from mcm.paths import ensure_output_dirs  # noqa: E402
from mcm.plots import plot_jane_doe, setup_style  # noqa: E402


def main() -> None:
    ensure_output_dirs()
    reproduction = run_reproduction()
    setup_style()
    plot_jane_doe(reproduction)

    validation = reproduction["validation"]
    print("\nValidación frente al paper (Pfeifer & Carraway, 2000)\n")
    print(validation.to_string(index=False))
    print(
        "\nError absoluto máximo: "
        f"${validation['diferencia_abs'].max():.4f} "
        f"({validation['diferencia_relativa_pct'].abs().max():.3f} %)."
    )
    print("Tablas: results/tables/t01_jane_doe_horizontes.csv y t02_validacion_paper.csv")
    print("Figura: results/figures/f01_convergencia_jane_doe.png")


if __name__ == "__main__":
    main()
