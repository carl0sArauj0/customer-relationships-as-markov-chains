"""Experimentos del proyecto: reproducción, barridos, comparación y simulación."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from .catalog import CatalogModel, PolicyResult, default_model, load_probabilities
from .paths import TABLES_DIR, ensure_output_dirs
from .recency import jane_doe_model
from .simulation import SimulationResult, simulate_customers

# Valores publicados en Pfeifer & Carraway (2000) para validar la implementación.
PAPER_JANE_FINITE_T4 = (50.115, 4.220, 0.592, -1.980, 0.0)
PAPER_JANE_INFINITE = (52.320, 5.554, 1.251, -1.820, 0.0)
PAPER_JANE_CUTOFF3 = (53.149, 6.621, 2.644, 0.0, 0.0)
PAPER_CATALOG_CURRENT_M1 = 89.264
PAPER_CATALOG_OPTIMAL_M1 = 89.267
PAPER_CATALOG_CURRENT_M2 = 69.470
PAPER_CATALOG_POLICY_3691214 = 71.487
PAPER_CATALOG_POLICY_812151617 = 74.519
PAPER_CATALOG_OPTIMAL_M2 = 74.523


def save_table(df: pd.DataFrame, filename: str) -> Path:
    """Guarda una tabla CSV en ``results/tables`` y devuelve la ruta."""
    ensure_output_dirs()
    path = TABLES_DIR / filename
    df.to_csv(path, index=False, float_format="%.6f")
    return path


def _policy_label(policy: tuple[int, ...] | None) -> str:
    if policy is None:
        return "no monótona"
    return "(" + ", ".join(str(c) for c in policy) + ")"


def run_reproduction() -> dict[str, Any]:
    """Reproduce los ejemplos del paper y construye la tabla de validación."""
    jd = jane_doe_model()
    horizons = list(range(0, 11))
    jane_table = pd.DataFrame(jd.value_table(horizons))
    save_table(jane_table, "t01_jane_doe_horizontes.csv")

    finite4 = jd.ltv(horizon=4)
    infinite = jd.ltv()
    cutoff3 = jd.cutoff_policy(3)

    rows: list[dict[str, Any]] = []

    def add_validation(caso: str, metrica: str, paper: float, calculado: float) -> None:
        diff = float(calculado - paper)
        rows.append(
            {
                "caso": caso,
                "metrica": metrica,
                "valor_paper": float(paper),
                "valor_calculado": float(calculado),
                "diferencia": diff,
                "diferencia_relativa_pct": float(diff / abs(paper) * 100.0) if paper else 0.0,
            }
        )

    for i, r in enumerate(range(1, 6)):
        add_validation("Jane Doe, T=4", f"V(r={r})", PAPER_JANE_FINITE_T4[i], finite4[i])
    for i, r in enumerate(range(1, 6)):
        add_validation("Jane Doe, T=infinito", f"V(r={r})", PAPER_JANE_INFINITE[i], infinite[i])
    for i, r in enumerate(range(1, 6)):
        add_validation("Jane Doe, corte en r=4", f"V(r={r})", PAPER_JANE_CUTOFF3[i], cutoff3[i])

    catalog_m1 = default_model(mailing_cost=1.0)
    catalog_m2 = default_model(mailing_cost=2.0)
    current_m1 = catalog_m1.evaluate_policy((24,) * 5)
    optimal_m1 = catalog_m1.policy_iteration()
    current_m2 = catalog_m2.evaluate_policy((24,) * 5)
    optimal_m2 = catalog_m2.policy_iteration()

    add_validation("Catálogo, M=$1, política actual", "LTV(1,1)", PAPER_CATALOG_CURRENT_M1, current_m1.ltv)
    add_validation("Catálogo, M=$1, política óptima", "LTV(1,1)", PAPER_CATALOG_OPTIMAL_M1, optimal_m1.optimal_ltv)
    add_validation("Catálogo, M=$2, política actual", "LTV(1,1)", PAPER_CATALOG_CURRENT_M2, current_m2.ltv)
    add_validation(
        "Catálogo, M=$2, política (3,6,9,12,14)",
        "LTV(1,1)",
        PAPER_CATALOG_POLICY_3691214,
        catalog_m2.evaluate_policy((3, 6, 9, 12, 14)).ltv,
    )
    add_validation(
        "Catálogo, M=$2, política (8,12,15,16,17)",
        "LTV(1,1)",
        PAPER_CATALOG_POLICY_812151617,
        catalog_m2.evaluate_policy((8, 12, 15, 16, 17)).ltv,
    )
    add_validation(
        "Catálogo, M=$2, política óptima",
        "LTV(1,1)",
        PAPER_CATALOG_OPTIMAL_M2,
        optimal_m2.optimal_ltv,
    )

    validation = pd.DataFrame(rows)
    validation["diferencia_abs"] = validation["diferencia"].abs()
    save_table(validation, "t02_validacion_paper.csv")

    return {
        "jane_model": jd,
        "jane_table": jane_table,
        "validation": validation,
        "catalog_m1": catalog_m1,
        "catalog_m2": catalog_m2,
        "current_m1": current_m1,
        "optimal_m1": optimal_m1,
        "current_m2": current_m2,
        "optimal_m2": optimal_m2,
    }


def _catalog_policy_rows(model: CatalogModel, current: PolicyResult, optimal: PolicyResult) -> pd.DataFrame:
    policies: list[tuple[str, tuple[int, ...]]] = [
        ("Actual (24,24,24,24,24)", (24, 24, 24, 24, 24)),
        ("Intermedia (3,6,9,12,14)", (3, 6, 9, 12, 14)),
        ("Cuasi-óptima (8,12,15,16,17)", (8, 12, 15, 16, 17)),
    ]
    if optimal.cutoffs is not None and optimal.cutoffs not in [p for _, p in policies]:
        policies.append((f"Óptima calculada {_policy_label(optimal.cutoffs)}", optimal.cutoffs))

    rows: list[dict[str, Any]] = []
    for label, policy in policies:
        res = model.evaluate_policy(policy)
        metrics = model.policy_metrics(res)
        rows.append(
            {
                "costo_marketing": model.mailing_cost,
                "politica": label,
                "cortes": _policy_label(policy),
                "ltv": res.ltv,
                "ganancia_vs_actual": res.ltv - current.ltv,
                "ganancia_pct": (res.ltv - current.ltv) / current.ltv * 100.0,
                "compras_totales": metrics["expected_total_purchases"],
                "vida_activa_periodos": metrics["expected_active_periods"],
                "es_optima": policy == optimal.cutoffs,
            }
        )
    return pd.DataFrame(rows)


def run_policy_experiments() -> dict[str, Any]:
    """Barridos de costo, comparación de políticas, sensibilidad y recompra."""
    catalog_m1 = default_model(mailing_cost=1.0)
    catalog_m2 = default_model(mailing_cost=2.0)
    current_m1 = catalog_m1.evaluate_policy((24,) * 5)
    current_m2 = catalog_m2.evaluate_policy((24,) * 5)
    optimal_m1 = catalog_m1.policy_iteration()
    optimal_m2 = catalog_m2.policy_iteration()

    # --- Políticas representativas y su valor ---------------------------------
    policies_m1 = _catalog_policy_rows(catalog_m1, current_m1, optimal_m1.optimal)
    policies_m2 = _catalog_policy_rows(catalog_m2, current_m2, optimal_m2.optimal)
    catalog_policies = pd.concat([policies_m1, policies_m2], ignore_index=True)
    save_table(catalog_policies, "t03_politicas_catalogo.csv")

    # --- Traza del algoritmo de mejora de política ----------------------------
    trace_rows: list[dict[str, Any]] = []
    for model, result in [(catalog_m1, optimal_m1), (catalog_m2, optimal_m2)]:
        for step in result.steps:
            trace_rows.append(
                {
                    "costo_marketing": model.mailing_cost,
                    "iteracion": step.iteration,
                    "politica": _policy_label(step.policy),
                    "ltv": step.ltv,
                    "estados_cambiados": step.changed_states,
                    "max_q_estado_abandonado": (
                        step.max_q_dropped if np.isfinite(step.max_q_dropped) else np.nan
                    ),
                    "min_q_estado_contactado": (
                        step.min_q_contacted if np.isfinite(step.min_q_contacted) else np.nan
                    ),
                }
            )
    trace = pd.DataFrame(trace_rows)
    save_table(trace, "t04_iteracion_politicas.csv")

    # --- Grids de valor por estado -------------------------------------------
    def value_grid_df(result: PolicyResult) -> pd.DataFrame:
        grid = pd.DataFrame(result.value_grid, columns=[f"f{f}" for f in range(1, 6)])
        grid.insert(0, "recencia", np.arange(1, 25))
        return grid

    value_current = value_grid_df(current_m2)
    value_optimal = value_grid_df(optimal_m2.optimal)
    save_table(value_current, "t10_valor_estados_actual.csv")
    save_table(value_optimal, "t11_valor_estados_optimo.csv")

    # --- Barrido de costo de marketing ---------------------------------------
    costs = [0.5, 0.75, 1.0, 1.25, 1.5, 1.75, 2.0, 2.25, 2.5, 2.75, 3.0, 3.5, 4.0]
    cost_rows: list[dict[str, Any]] = []
    for cost in costs:
        model = default_model(mailing_cost=cost)
        current = model.evaluate_policy((24,) * 5)
        optimal = model.policy_iteration()
        cuts = optimal.optimal_policy or (0,) * 5
        metrics = model.policy_metrics(optimal.optimal)
        cost_rows.append(
            {
                "costo_marketing": cost,
                "ltv_actual": current.ltv,
                "ltv_optimo": optimal.optimal_ltv,
                "ganancia": optimal.optimal_ltv - current.ltv,
                "ganancia_pct": (optimal.optimal_ltv - current.ltv) / current.ltv * 100.0,
                "c1": cuts[0],
                "c2": cuts[1],
                "c3": cuts[2],
                "c4": cuts[3],
                "c5": cuts[4],
                "cortes": _policy_label(optimal.optimal_policy),
                "compras_totales": metrics["expected_total_purchases"],
                "vida_activa_periodos": metrics["expected_active_periods"],
            }
        )
    cost_sweep = pd.DataFrame(cost_rows)
    save_table(cost_sweep, "t05_barrido_costo.csv")

    # --- Comparación de políticas a M = $2 -----------------------------------
    comparison_policies: list[tuple[str, tuple[int, ...]]] = [
        ("Actual (24,24,24,24,24)", (24, 24, 24, 24, 24)),
        ("Uniforme 6 (6,6,6,6,6)", (6, 6, 6, 6, 6)),
        ("Uniforme 12 (12,12,12,12,12)", (12, 12, 12, 12, 12)),
        ("Escalonada (6,9,12,15,18)", (6, 9, 12, 15, 18)),
        ("Intermedia (3,6,9,12,14)", (3, 6, 9, 12, 14)),
        ("Cuasi-óptima (8,12,15,16,17)", (8, 12, 15, 16, 17)),
    ]
    if optimal_m2.optimal_policy and optimal_m2.optimal_policy not in [p for _, p in comparison_policies]:
        comparison_policies.append((f"Óptima {_policy_label(optimal_m2.optimal_policy)}", optimal_m2.optimal_policy))

    comparison_rows: list[dict[str, Any]] = []
    for order, (label, policy) in enumerate(comparison_policies):
        res = catalog_m2.evaluate_policy(policy)
        metrics = catalog_m2.policy_metrics(res)
        comparison_rows.append(
            {
                "orden": order,
                "politica": label,
                "cortes": _policy_label(policy),
                "ltv": res.ltv,
                "ganancia_vs_actual": res.ltv - current_m2.ltv,
                "ganancia_pct": (res.ltv - current_m2.ltv) / current_m2.ltv * 100.0,
                "compras_totales": metrics["expected_total_purchases"],
                "vida_activa_periodos": metrics["expected_active_periods"],
            }
        )
    comparison = pd.DataFrame(comparison_rows).sort_values("ltv", ascending=False).reset_index(drop=True)
    save_table(comparison, "t06_comparacion_politicas.csv")

    # --- Sensibilidad costo x tasa de descuento -------------------------------
    discounts = [0.01, 0.02, 0.03, 0.05, 0.07, 0.10, 0.15]
    sensitivity_rows: list[dict[str, Any]] = []
    for cost in costs:
        for discount in discounts:
            model = default_model(mailing_cost=cost, d=discount)
            current = model.evaluate_policy((24,) * 5)
            optimal = model.policy_iteration()
            cuts = optimal.optimal_policy or (0,) * 5
            sensitivity_rows.append(
                {
                    "costo_marketing": cost,
                    "descuento": discount,
                    "ltv_actual": current.ltv,
                    "ltv_optimo": optimal.optimal_ltv,
                    "ganancia": optimal.optimal_ltv - current.ltv,
                    "ganancia_pct": (optimal.optimal_ltv - current.ltv) / current.ltv * 100.0,
                    "c1": cuts[0],
                    "c2": cuts[1],
                    "c3": cuts[2],
                    "c4": cuts[3],
                    "c5": cuts[4],
                }
            )
    sensitivity = pd.DataFrame(sensitivity_rows)
    save_table(sensitivity, "t08_sensibilidad_costo_descuento.csv")

    # --- Sensibilidad a las probabilidades de recompra -----------------------
    base_p = load_probabilities()
    multipliers = [0.8, 0.9, 1.0, 1.1, 1.2]
    repurchase_rows: list[dict[str, Any]] = []
    baseline_ltv: float | None = None
    for mult in multipliers:
        p_scaled = np.clip(base_p * mult, 0.0, 0.99)
        model = CatalogModel(probabilities=p_scaled, nc=60.0, mailing_cost=2.0, d=0.03)
        current = model.evaluate_policy((24,) * 5)
        optimal = model.policy_iteration()
        if mult == 1.0:
            baseline_ltv = optimal.optimal_ltv
        cuts = optimal.optimal_policy or (0,) * 5
        repurchase_rows.append(
            {
                "multiplicador": mult,
                "ltv_actual": current.ltv,
                "ltv_optimo": optimal.optimal_ltv,
                "c1": cuts[0],
                "c2": cuts[1],
                "c3": cuts[2],
                "c4": cuts[3],
                "c5": cuts[4],
            }
        )
    repurchase = pd.DataFrame(repurchase_rows)
    if baseline_ltv is not None:
        repurchase["cambio_vs_base_pct"] = (
            repurchase["ltv_optimo"] - baseline_ltv
        ) / baseline_ltv * 100.0
    save_table(repurchase, "t09_barrido_probabilidades.csv")

    return {
        "catalog_policies": catalog_policies,
        "trace": trace,
        "value_current": value_current,
        "value_optimal": value_optimal,
        "cost_sweep": cost_sweep,
        "comparison": comparison,
        "sensitivity": sensitivity,
        "repurchase": repurchase,
        "catalog_m1": catalog_m1,
        "catalog_m2": catalog_m2,
        "current_m2": current_m2,
        "optimal_m2": optimal_m2,
        "model_metrics": catalog_m2.policy_metrics(optimal_m2.optimal),
    }


def run_monte_carlo(n_customers: int = 20_000, seed: int = 2026) -> dict[str, Any]:
    """Simula clientes individuales bajo la política actual y la óptima."""
    model = default_model(mailing_cost=2.0)
    current = model.evaluate_policy((24,) * 5)
    optimal = model.policy_iteration()
    analytic = model.policy_metrics(optimal.optimal)

    simulation = simulate_customers(
        model,
        optimal.optimal,
        n_customers=n_customers,
        seed=seed,
        store_paths=25,
    )
    summary = simulation.summary(
        analytic_ltv=optimal.optimal_ltv,
        analytic_purchases=analytic["expected_total_purchases"],
        analytic_lifetime=analytic["expected_active_periods"],
    )

    rows: list[dict[str, Any]] = [
        {
            "metrica": "LTV medio (USD)",
            "valor_analitico": optimal.optimal_ltv,
            "valor_simulado": summary["ltv_medio"],
            "diferencia": summary["diferencia_ltv"],
            "error_estandar": summary["ltv_error_estandar"],
            "z": summary["z_ltv"],
        },
        {
            "metrica": "LTV mediano (USD)",
            "valor_analitico": np.nan,
            "valor_simulado": summary["ltv_mediano"],
            "diferencia": np.nan,
            "error_estandar": np.nan,
            "z": np.nan,
        },
        {
            "metrica": "LTV percentil 5 (USD)",
            "valor_analitico": np.nan,
            "valor_simulado": summary["ltv_p05"],
            "diferencia": np.nan,
            "error_estandar": np.nan,
            "z": np.nan,
        },
        {
            "metrica": "LTV percentil 95 (USD)",
            "valor_analitico": np.nan,
            "valor_simulado": summary["ltv_p95"],
            "diferencia": np.nan,
            "error_estandar": np.nan,
            "z": np.nan,
        },
        {
            "metrica": "Compras totales medias",
            "valor_analitico": analytic["expected_total_purchases"],
            "valor_simulado": summary["compras_medias"],
            "diferencia": summary["diferencia_compras"],
            "error_estandar": np.nan,
            "z": np.nan,
        },
        {
            "metrica": "Vida activa media (periodos)",
            "valor_analitico": analytic["expected_active_periods"],
            "valor_simulado": summary["vida_activa_media"],
            "diferencia": summary["diferencia_vida_activa"],
            "error_estandar": np.nan,
            "z": np.nan,
        },
        {
            "metrica": "Proporción con LTV <= 0",
            "valor_analitico": np.nan,
            "valor_simulado": summary["proporcion_ltv_no_positivo"],
            "diferencia": np.nan,
            "error_estandar": np.nan,
            "z": np.nan,
        },
        {
            "metrica": "Proporción sin recompra",
            "valor_analitico": analytic["probability_no_repurchase"],
            "valor_simulado": summary["proporcion_sin_recompra"],
            "diferencia": summary["proporcion_sin_recompra"]
            - analytic["probability_no_repurchase"],
            "error_estandar": np.sqrt(
                analytic["probability_no_repurchase"]
                * (1.0 - analytic["probability_no_repurchase"])
                / n_customers
            ),
            "z": (
                summary["proporcion_sin_recompra"]
                - analytic["probability_no_repurchase"]
            )
            / np.sqrt(
                analytic["probability_no_repurchase"]
                * (1.0 - analytic["probability_no_repurchase"])
                / n_customers
            ),
        },
    ]
    summary_df = pd.DataFrame(rows)
    save_table(summary_df, "t07_resumen_montecarlo.csv")

    # Distribución binned para las gráficas de la presentación en R.
    counts, edges = np.histogram(simulation.pv, bins=52, range=(40.0, 560.0))
    distribution = pd.DataFrame(
        {
            "limite_inferior": edges[:-1],
            "limite_superior": edges[1:],
            "punto_medio": (edges[:-1] + edges[1:]) / 2.0,
            "conteo": counts.astype(int),
            "densidad": counts / (n_customers * (edges[1] - edges[0])),
        }
    )
    save_table(distribution, "t14_distribucion_ltv.csv")

    curves_opt = model.survival_and_purchases(optimal.optimal, periods=40)
    curves_current = model.survival_and_purchases(current, periods=40)
    curves_opt["politica"] = "Óptima (9,12,15,16,17)"
    curves_current["politica"] = "Actual (24,24,24,24,24)"
    curves = pd.concat([curves_current, curves_opt], ignore_index=True)
    save_table(curves, "t13_curvas_cohorte.csv")

    # Muestra de trayectorias para la figura de caminos simulados.
    if simulation.paths is not None:
        path_rows: list[dict[str, Any]] = []
        n_paths = min(20, simulation.paths.shape[0])
        for customer in range(n_paths):
            for period in range(40):
                idx = int(simulation.paths[customer, period])
                if idx < 0 or idx == model.absorb_idx:
                    recency, frequency, active = 25, 0, 0
                else:
                    recency = idx // model.frequency_max + 1
                    frequency = idx % model.frequency_max + 1
                    active = 1
                path_rows.append(
                    {
                        "cliente": customer + 1,
                        "periodo": period,
                        "recencia": recency,
                        "frecuencia": frequency,
                        "activo": active,
                    }
                )
        paths_df = pd.DataFrame(path_rows)
        save_table(paths_df, "t12_trayectorias_muestra.csv")
    else:
        paths_df = pd.DataFrame()

    return {
        "model": model,
        "current": current,
        "optimal": optimal,
        "simulation": simulation,
        "summary": summary_df,
        "curves": curves,
        "paths": paths_df,
        "analytic": analytic,
        "summary_dict": summary,
    }


def write_summary_json(
    reproduction: dict[str, Any],
    policies: dict[str, Any],
    montecarlo: dict[str, Any],
) -> Path:
    """Escribe un JSON con los principales resultados numéricos."""
    ensure_output_dirs()
    current_m2 = policies["current_m2"]
    optimal_m2 = policies["optimal_m2"]
    cost_sweep = policies["cost_sweep"]
    sensitivity = policies["sensitivity"]
    comparison = policies["comparison"]
    best_comparison = comparison.iloc[0]

    summary = {
        "paper": {
            "referencia": "Pfeifer & Carraway (2000), Journal of Interactive Marketing 14(2), 43-55",
            "ejemplo_jane_doe": {
                "d": 0.20,
                "nc": 40.0,
                "m": 4.0,
                "ltv_infinito_r1": float(reproduction["jane_model"].ltv()[0]),
                "ltv_horizonte_4_r1": float(reproduction["jane_model"].ltv(horizon=4)[0]),
                "ltv_politica_corte_3_r1": float(reproduction["jane_model"].cutoff_policy(3)[0]),
            },
            "validacion": {
                "error_abs_maximo": float(reproduction["validation"]["diferencia_abs"].max()),
                "error_relativo_maximo_pct": float(
                    reproduction["validation"]["diferencia_relativa_pct"].abs().max()
                ),
                "nota": "Diferencias atribuibles al redondeo de la tabla de probabilidades a tres decimales.",
            },
        },
        "catalogo": {
            "parametros": {"nc": 60.0, "d": 0.03, "recencia_max": 24, "frecuencia_max": 5},
            "m1": {
                "ltv_actual": float(reproduction["current_m1"].ltv),
                "ltv_optimo": float(reproduction["optimal_m1"].optimal_ltv),
                "politica_optima": list(reproduction["optimal_m1"].optimal_policy or []),
            },
            "m2": {
                "ltv_actual": float(current_m2.ltv),
                "ltv_optimo": float(optimal_m2.optimal_ltv),
                "ganancia": float(optimal_m2.optimal_ltv - current_m2.ltv),
                "ganancia_pct": float(
                    (optimal_m2.optimal_ltv - current_m2.ltv) / current_m2.ltv * 100.0
                ),
                "politica_optima": list(optimal_m2.optimal_policy or []),
                "vida_activa_esperada": float(
                    policies["model_metrics"]["expected_active_periods"]
                )
                if "model_metrics" in policies
                else None,
            },
            "mejor_politica_comparada": {
                "politica": str(best_comparison["politica"]),
                "ltv": float(best_comparison["ltv"]),
            },
            "barrido_costo": {
                "costo_min": float(cost_sweep["costo_marketing"].min()),
                "costo_max": float(cost_sweep["costo_marketing"].max()),
                "ltv_optimo_min": float(cost_sweep["ltv_optimo"].min()),
                "ltv_optimo_max": float(cost_sweep["ltv_optimo"].max()),
            },
            "sensibilidad": {
                "ltv_optimo_min": float(sensitivity["ltv_optimo"].min()),
                "ltv_optimo_max": float(sensitivity["ltv_optimo"].max()),
            },
        },
        "montecarlo": {
            "n_clientes": int(montecarlo["simulation"].n_customers),
            "semilla": int(montecarlo["simulation"].seed),
            "ltv_medio": float(montecarlo["simulation"].pv.mean()),
            "ltv_mediano": float(np.median(montecarlo["simulation"].pv)),
            "ltv_p05": float(np.quantile(montecarlo["simulation"].pv, 0.05)),
            "ltv_p95": float(np.quantile(montecarlo["simulation"].pv, 0.95)),
            "ltv_analitico": float(montecarlo["optimal"].optimal_ltv),
            "z_ltv": float(montecarlo["summary_dict"]["z_ltv"]),
            "compras_medias": float(montecarlo["simulation"].purchases.mean()),
            "vida_activa_media": float(montecarlo["simulation"].lifetime.mean()),
            "proporcion_sin_recompra_analitica": float(
                montecarlo["analytic"]["probability_no_repurchase"]
            ),
            "proporcion_sin_recompra_simulada": float(
                montecarlo["summary_dict"]["proporcion_sin_recompra"]
            ),
        },
    }
    path = Path(TABLES_DIR).parent / "resumen.json"
    path.write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
    return path
