"""Rutas del proyecto y utilidades de entrada/salida."""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = ROOT / "data"
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
DOCS_DIR = ROOT / "docs"
RESULTS_DIR = ROOT / "results"
TABLES_DIR = RESULTS_DIR / "tables"
FIGURES_DIR = RESULTS_DIR / "figures"


def ensure_output_dirs() -> None:
    """Crea las carpetas de resultados si no existen."""
    for directory in (TABLES_DIR, FIGURES_DIR, PROCESSED_DIR):
        directory.mkdir(parents=True, exist_ok=True)
