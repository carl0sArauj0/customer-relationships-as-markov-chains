"""Gráficas del proyecto con Matplotlib, Seaborn y Plotly."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import seaborn as sns
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.ticker import FuncFormatter

from .paths import FIGURES_DIR, ensure_output_dirs

# Paleta e identidad visual ------------------------------------------------
NAVY = "#12344D"
TEAL = "#0F7C7B"
AMBER = "#E0A526"
CORAL = "#D1495B"
GREEN = "#5C8D4E"
GRAY = "#6B7280"
LIGHT = "#E8EEF3"
CATEGORICAL = [NAVY, TEAL, AMBER, CORAL, GREEN]

DIVERGING = sns.diverging_palette(12, 190, s=85, l=45, as_cmap=True)
SEQUENTIAL = LinearSegmentedColormap.from_list(
    "mcm", ["#F7FBFC", "#CFE8E6", "#7FC8C2", "#2A9D8F", "#12344D"]
)


def setup_style() -> None:
    """Configura un estilo consistente y legible para todas las figuras."""
    sns.set_theme(style="whitegrid", context="notebook")
    plt.rcParams.update(
        {
            "figure.dpi": 150,
            "savefig.dpi": 220,
            "savefig.bbox": "tight",
            "font.family": "sans-serif",
            "font.sans-serif": ["Lato", "DejaVu Sans"],
            "axes.titleweight": "bold",
            "axes.titlesize": 14,
            "axes.titlelocation": "left",
            "axes.labelsize": 10.5,
            "axes.labelcolor": "#374151",
            "axes.edgecolor": "#D1D5DB",
            "axes.linewidth": 0.8,
            "axes.grid": True,
            "grid.color": "#E5E7EB",
            "grid.linewidth": 0.7,
            "grid.alpha": 0.8,
            "xtick.color": "#4B5563",
            "ytick.color": "#4B5563",
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "legend.fontsize": 9,
            "legend.frameon": False,
            "axes.spines.top": False,
            "axes.spines.right": False,
        }
    )


def save_figure(fig: plt.Figure, stem: str) -> dict[str, Path]:
    """Guarda una figura en PNG y PDF dentro de ``results/figures``."""
    ensure_output_dirs()
    png = FIGURES_DIR / f"{stem}.png"
    pdf = FIGURES_DIR / f"{stem}.pdf"
    fig.savefig(png, dpi=220, bbox_inches="tight", facecolor="white")
    fig.savefig(pdf, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return {"png": png, "pdf": pdf}


def _currency(x: float, _pos: int | None = None) -> str:
    return f"${x:,.0f}" if abs(x) >= 10 else f"${x:,.1f}"


def _format_currency_axis(ax: plt.Axes, axis: str = "y") -> None:
    formatter = FuncFormatter(_currency)
    if axis == "y":
        ax.yaxis.set_major_formatter(formatter)
    else:
        ax.xaxis.set_major_formatter(formatter)


def _subtitle(ax: plt.Axes, text: str, y: float = 1.004) -> None:
    ax.text(
        0.0,
        y,
        text,
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=8.5,
        color=GRAY,
    )


def _short_policy(policy: tuple[int, ...] | None) -> str:
    if policy is None:
        return "—"
    return "/".join(str(c) for c in policy)


def plot_jane_doe(reproduction: dict[str, Any]) -> dict[str, Path]:
    jane = reproduction["jane_table"]
    finite = jane[jane["horizonte"] != "infinito"].copy()
    finite["horizonte"] = finite["horizonte"].astype(int)
    infinite = jane[jane["horizonte"] == "infinito"].iloc[0]

    fig, ax = plt.subplots(figsize=(8.6, 5.2))
    for i, r in enumerate(range(1, 5)):
        color = CATEGORICAL[i]
        ax.plot(
            finite["horizonte"],
            finite[f"r={r}"],
            marker="o",
            markersize=4.5,
            linewidth=2.0,
            color=color,
            label=f"r = {r}",
        )
        ax.axhline(
            infinite[f"r={r}"],
            color=color,
            linestyle=(0, (4, 3)),
            linewidth=1.1,
            alpha=0.75,
        )
    ax.axvline(4, color=GRAY, linestyle=":", linewidth=1.2)
    ax.annotate(
        "T = 4\n(ejemplo del paper)",
        xy=(4, ax.get_ylim()[1] * 0.55),
        xytext=(8, 0),
        textcoords="offset points",
        fontsize=8,
        color=GRAY,
        va="center",
    )

    ax.set_xlabel("Horizonte T (periodos)")
    ax.set_ylabel("Valor presente esperado (USD)")
    ax.set_title("Convergencia del valor presente al horizonte infinito", pad=24)
    _subtitle(ax, "Jane Doe · d = 0.20, NC = $40, M = $4 · líneas punteadas: horizonte infinito")
    ax.set_xlim(0, 10)
    _format_currency_axis(ax)
    ax.legend(
        title="Recencia inicial",
        ncol=4,
        loc="upper center",
        bbox_to_anchor=(0.5, -0.18),
    )
    return save_figure(fig, "f01_convergencia_jane_doe")


def plot_value_heatmap(policies: dict[str, Any]) -> dict[str, Path]:
    data = policies["value_current"].set_index("recencia")
    values = data.to_numpy()
    cutoffs = policies["optimal_m2"].optimal_policy or (24,) * 5

    fig, ax = plt.subplots(figsize=(8.2, 10.0))
    norm = TwoSlopeNorm(vmin=float(values.min()), vcenter=0.0, vmax=float(values.max()))
    sns.heatmap(
        values,
        ax=ax,
        cmap=DIVERGING,
        norm=norm,
        linewidths=0.6,
        linecolor="white",
        cbar_kws={"label": "LTV esperado (USD)", "shrink": 0.82},
        xticklabels=[f"f = {f}" for f in range(1, 6)],
        yticklabels=[str(r) for r in range(1, 25)],
    )
    ax.set_xlabel("Frecuencia")
    ax.set_ylabel("Recencia")
    ax.set_title("Valor esperado por estado bajo la política actual", pad=24)
    _subtitle(ax, "M = $2, NC = $60, d = 3% · la línea marca el último estado que contacta la política óptima")
    ax.plot(
        np.arange(5) + 0.5,
        np.array(cutoffs) - 0.5,
        color="white",
        marker="o",
        markersize=7,
        markeredgecolor=NAVY,
        linewidth=2.4,
    )
    ax.tick_params(axis="y", rotation=0)
    return save_figure(fig, "f02_mapa_valor_actual")


def plot_policy_iteration(policies: dict[str, Any]) -> dict[str, Path]:
    trace = policies["trace"]
    fig, axes = plt.subplots(
        1, 2, figsize=(12.5, 5.1), gridspec_kw={"width_ratios": [1.0, 1.15]}
    )

    ax = axes[0]
    for i, cost in enumerate([1.0, 2.0]):
        sub = trace[trace["costo_marketing"] == cost].sort_values("iteracion")
        color = TEAL if cost == 1.0 else CORAL
        ax.plot(
            sub["iteracion"],
            sub["ltv"],
            marker="o",
            markersize=7,
            linewidth=2.2,
            color=color,
            label=f"M = ${cost:.0f}",
        )
        for _, row in sub.iterrows():
            ax.annotate(
                _short_policy(
                    tuple(int(v) for v in row["politica"].strip("()").split(","))
                )
                if isinstance(row["politica"], str) and row["politica"].startswith("(")
                else "—",
                (row["iteracion"], row["ltv"]),
                xytext=(0, 9),
                textcoords="offset points",
                ha="center",
                fontsize=6.6,
                color=GRAY,
            )
    ax.set_xlabel("Iteración")
    ax.set_ylabel("LTV de la política evaluada (USD)")
    ax.set_title("Mejora iterativa del valor", pad=24)
    _subtitle(ax, "Cada punto evalúa una política de cortes; el último es el óptimo")
    ax.set_ylim(trace["ltv"].min() - 4.0, trace["ltv"].max() + 5.0)
    ax.set_xticks(np.arange(0, int(trace["iteracion"].max()) + 1))
    _format_currency_axis(ax)
    ax.legend(loc="lower right")

    ax = axes[1]
    sub = trace[trace["costo_marketing"] == 2.0].sort_values("iteracion")
    policies_list = [
        tuple(int(v) for v in s.strip("()").split(","))
        if isinstance(s, str) and s.startswith("(")
        else None
        for s in sub["politica"]
    ]
    for f in range(5):
        ys = [p[f] if p is not None else np.nan for p in policies_list]
        ax.plot(
            sub["iteracion"],
            ys,
            marker="o",
            markersize=5,
            linewidth=1.8,
            color=CATEGORICAL[f],
            label=f"f = {f + 1}",
        )
    ax.set_xlabel("Iteración")
    ax.set_ylabel("Corte de recencia")
    ax.set_title("Evolución de los cortes (M = $2)", pad=24)
    _subtitle(ax, "El corte indica la última recencia que se contacta para cada frecuencia")
    ax.set_ylim(0, 25)
    ax.set_xticks(np.arange(0, int(trace["iteracion"].max()) + 1))
    ax.legend(ncol=5, loc="upper right")
    return save_figure(fig, "f03_iteracion_politicas")


def plot_cost_sweep(policies: dict[str, Any]) -> dict[str, Path]:
    data = policies["cost_sweep"]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.0))

    ax = axes[0]
    ax.fill_between(
        data["costo_marketing"],
        data["ltv_actual"],
        data["ltv_optimo"],
        color=AMBER,
        alpha=0.18,
        label="Ganancia de optimizar",
    )
    ax.plot(
        data["costo_marketing"],
        data["ltv_actual"],
        marker="o",
        markersize=5,
        linewidth=2.2,
        color=GRAY,
        label="Política actual (24,24,24,24,24)",
    )
    ax.plot(
        data["costo_marketing"],
        data["ltv_optimo"],
        marker="o",
        markersize=5,
        linewidth=2.2,
        color=TEAL,
        label="Política óptima",
    )
    ax.axvline(2.0, color=CORAL, linestyle=":", linewidth=1.2)
    y_paper = data.loc[(data["costo_marketing"] - 2.0).abs().idxmin(), "ltv_optimo"]
    ax.annotate(
        "caso del paper\nM = $2",
        xy=(2.0, y_paper),
        xytext=(6, -28),
        textcoords="offset points",
        fontsize=8,
        color=CORAL,
    )
    ax.set_xlabel("Costo de marketing por periodo M (USD)")
    ax.set_ylabel("LTV esperado (USD)")
    ax.set_xticks([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0])
    ax.set_xlim(0.35, 4.15)
    ax.set_title("El costo de contacto cambia el valor del cliente", pad=24)
    _subtitle(ax, "NC = $60, d = 3%")
    _format_currency_axis(ax)
    ax.legend(loc="upper right")

    ax = axes[1]
    for f in range(1, 6):
        ax.step(
            data["costo_marketing"],
            data[f"c{f}"],
            where="mid",
            marker="o",
            markersize=4,
            linewidth=1.9,
            color=CATEGORICAL[f - 1],
            label=f"f = {f}",
        )
    ax.axvline(2.0, color=CORAL, linestyle=":", linewidth=1.2)
    ax.set_xlabel("Costo de marketing por periodo M (USD)")
    ax.set_ylabel("Corte óptimo de recencia")
    ax.set_xticks([0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0])
    ax.set_xlim(0.35, 4.15)
    ax.set_title("Política óptima según el costo", pad=24)
    _subtitle(ax, "A mayor costo, la empresa debe cortar antes a los clientes")
    ax.set_ylim(0, 25)
    ax.legend(ncol=5, loc="upper right")
    return save_figure(fig, "f04_ltv_vs_costo")


def plot_policy_comparison(policies: dict[str, Any]) -> dict[str, Path]:
    data = policies["comparison"].sort_values("ltv", ascending=True).reset_index(drop=True)
    colors = []
    for label in data["politica"]:
        if "Óptima" in label:
            colors.append(TEAL)
        elif "Actual" in label:
            colors.append(GRAY)
        else:
            colors.append("#9DB4C0")

    fig, ax = plt.subplots(figsize=(9.5, 5.6))
    bars = ax.barh(data["politica"], data["ltv"], color=colors, height=0.62)
    for bar, value in zip(bars, data["ltv"]):
        ax.text(
            value + 0.4,
            bar.get_y() + bar.get_height() / 2,
            f"${value:,.2f}",
            va="center",
            fontsize=8.5,
            color="#111827",
        )
    ax.set_xlabel("LTV esperado (USD)")
    ax.set_ylabel("")
    ax.set_title("Comparación de políticas de contacto (M = $2)", pad=24)
    _subtitle(ax, "La política óptima supera a la actual y a las heurísticas de corte uniforme")
    ax.set_xlim(0, data["ltv"].max() * 1.14)
    _format_currency_axis(ax, axis="x")
    return save_figure(fig, "f05_comparacion_politicas")


def plot_monte_carlo(montecarlo: dict[str, Any]) -> dict[str, Path]:
    sim = montecarlo["simulation"]
    pv = sim.pv
    analytic = montecarlo["optimal"].optimal_ltv
    mean = float(pv.mean())
    median = float(np.median(pv))
    p05, p95 = np.quantile(pv, [0.05, 0.95])

    fig, ax = plt.subplots(figsize=(9.2, 5.4))
    ax.axvspan(p05, p95, color=TEAL, alpha=0.08, label="Banda P5–P95")
    sns.histplot(
        pv,
        bins=70,
        stat="density",
        color=TEAL,
        alpha=0.45,
        edgecolor="white",
        linewidth=0.4,
        ax=ax,
    )
    sns.kdeplot(pv, color=NAVY, linewidth=2.0, ax=ax)
    ax.axvline(mean, color=CORAL, linewidth=2.0, label=f"Media simulada: ${mean:,.2f}")
    ax.axvline(
        analytic,
        color=AMBER,
        linestyle=(0, (4, 3)),
        linewidth=2.0,
        label=f"LTV analítico: ${analytic:,.2f}",
    )
    ax.axvline(
        median,
        color=GRAY,
        linestyle=":",
        linewidth=1.6,
        label=f"Mediana: ${median:,.2f}",
    )
    ax.set_xlabel("Valor presente por cliente (USD)")
    ax.set_ylabel("Densidad")
    ax.set_title("Distribución del valor de vida por cliente", pad=24)
    _subtitle(
        ax,
        f"{sim.n_customers:,} clientes simulados · política óptima M = $2 · semilla {sim.seed}",
    )
    _format_currency_axis(ax, axis="x")
    ax.legend(loc="upper right")
    return save_figure(fig, "f06_distribucion_ltv")


def plot_cohort_curves(montecarlo: dict[str, Any]) -> dict[str, Path]:
    curves = montecarlo["curves"]
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 4.9))

    ax = axes[0]
    for i, (label, sub) in enumerate(curves.groupby("politica", sort=False)):
        color = GRAY if "Actual" in label else TEAL
        ax.plot(
            sub["periodo"],
            sub["supervivencia"],
            linewidth=2.1,
            color=color,
            label=label,
        )
    ax.set_xlabel("Periodo")
    ax.set_ylabel("Probabilidad de seguir activo")
    ax.set_title("Supervivencia de la cohorte", pad=24)
    _subtitle(ax, "Probabilidad de que el cliente siga siendo contactado al inicio del periodo")
    ax.set_ylim(0, 1.02)
    ax.legend(loc="lower left")

    ax = axes[1]
    for label, sub in curves.groupby("politica", sort=False):
        color = GRAY if "Actual" in label else TEAL
        ax.plot(
            sub["periodo"],
            sub["compras_por_cliente"],
            linewidth=2.1,
            color=color,
            label=label,
        )
    ax.set_xlabel("Periodo")
    ax.set_ylabel("Compras esperadas por cliente")
    ax.set_title("Compras esperadas en cada periodo", pad=24)
    _subtitle(ax, "La política óptima concentra el esfuerzo en los clientes con mayor valor")
    ax.legend(loc="lower left")
    return save_figure(fig, "f07_supervivencia_compras")


def plot_trajectories(montecarlo: dict[str, Any]) -> dict[str, Path]:
    paths = montecarlo["paths"]
    customers = paths["cliente"].unique()
    colors = sns.color_palette("crest", n_colors=len(customers))

    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.0))
    for i, customer in enumerate(customers):
        sub = paths[paths["cliente"] == customer].sort_values("periodo")
        axes[0].plot(
            sub["periodo"],
            sub["recencia"],
            color=colors[i],
            linewidth=1.3,
            alpha=0.8 if i else 1.0,
        )
        axes[1].plot(
            sub["periodo"],
            sub["frecuencia"],
            color=colors[i],
            linewidth=1.3,
            alpha=0.8 if i else 1.0,
        )

    axes[0].set_xlabel("Periodo")
    axes[0].set_ylabel("Recencia")
    axes[0].set_title("Trayectorias de recencia", pad=24)
    _subtitle(axes[0], "Cada línea es un cliente; al comprar, la recencia vuelve a 1")
    axes[0].set_ylim(0.5, 25.5)
    axes[0].set_yticks([1, 5, 10, 15, 20, 25])
    axes[0].invert_yaxis()

    axes[1].set_xlabel("Periodo")
    axes[1].set_ylabel("Frecuencia")
    axes[1].set_title("Trayectorias de frecuencia", pad=24)
    _subtitle(axes[1], "La frecuencia aumenta con cada compra y se satura en 5")
    axes[1].set_ylim(0.5, 5.5)
    axes[1].set_yticks([1, 2, 3, 4, 5])
    return save_figure(fig, "f08_trayectorias")


def plot_sensitivity(policies: dict[str, Any]) -> dict[str, Path]:
    data = policies["sensitivity"]
    pivot = data.pivot(index="costo_marketing", columns="descuento", values="ltv_optimo")
    costs = pivot.index.to_numpy(dtype=float)
    discounts = pivot.columns.to_numpy(dtype=float)
    X, Y = np.meshgrid(discounts, costs)

    fig, ax = plt.subplots(figsize=(9.3, 5.8))
    mesh = ax.pcolormesh(X, Y, pivot.to_numpy(), shading="auto", cmap=SEQUENTIAL)
    contour = ax.contour(
        X,
        Y,
        pivot.to_numpy(),
        levels=7,
        colors="white",
        linewidths=0.8,
        alpha=0.65,
    )
    ax.clabel(contour, inline=True, fontsize=7, fmt="%.0f", colors="white")
    ax.scatter([0.03], [2.0], marker="*", s=180, color=AMBER, edgecolor="white", zorder=5)
    ax.annotate(
        "caso del paper",
        xy=(0.03, 2.0),
        xytext=(8, 8),
        textcoords="offset points",
        fontsize=8,
        color="white",
        weight="bold",
    )
    ax.set_xlabel("Tasa de descuento por periodo d")
    ax.set_ylabel("Costo de marketing por periodo M (USD)")
    ax.set_title("LTV óptimo según costo y tasa de descuento", pad=24)
    _subtitle(ax, "NC = $60; cada celda resume una optimización completa de la política")
    fig.colorbar(mesh, ax=ax, label="LTV óptimo (USD)", shrink=0.9)
    return save_figure(fig, "f09_sensibilidad_costo_descuento")


def plot_repurchase(policies: dict[str, Any]) -> dict[str, Path]:
    data = policies["repurchase"]
    fig, axes = plt.subplots(1, 2, figsize=(12.0, 4.8))

    ax = axes[0]
    ax.plot(
        data["multiplicador"],
        data["ltv_actual"],
        marker="o",
        linewidth=2.0,
        color=GRAY,
        label="Política actual",
    )
    ax.plot(
        data["multiplicador"],
        data["ltv_optimo"],
        marker="o",
        linewidth=2.2,
        color=TEAL,
        label="Política óptima",
    )
    ax.axvline(1.0, color=CORAL, linestyle=":", linewidth=1.2)
    ax.set_xlabel("Multiplicador de las probabilidades de recompra")
    ax.set_ylabel("LTV esperado (USD)")
    ax.set_xticks([0.8, 0.9, 1.0, 1.1, 1.2])
    ax.set_title("El valor de retener mejor a los clientes", pad=24)
    _subtitle(ax, "M = $2, NC = $60, d = 3%")
    _format_currency_axis(ax)
    ax.legend(loc="upper left")

    ax = axes[1]
    base = data.loc[data["multiplicador"] == 1.0, "ltv_optimo"].iloc[0]
    change = (data["ltv_optimo"] - base) / base * 100.0
    colors = [GRAY if m == 1.0 else TEAL for m in data["multiplicador"]]
    bars = ax.bar(data["multiplicador"].astype(str), change, color=colors, width=0.62)
    for bar, value in zip(bars, change):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            value + (0.15 if value >= 0 else -0.25),
            f"{value:+.1f}%",
            ha="center",
            va="bottom" if value >= 0 else "top",
            fontsize=8.5,
        )
    ax.axhline(0, color="#9CA3AF", linewidth=0.8)
    ax.set_xlabel("Multiplicador")
    ax.set_ylabel("Cambio del LTV óptimo vs. base")
    ax.set_title("Sensibilidad a las probabilidades de recompra", pad=24)
    _subtitle(ax, "Una mejora de 10% en la recompra puede valer varios dólares por cliente")
    return save_figure(fig, "f10_probabilidades_recompra")


def plot_surface_html(policies: dict[str, Any]) -> Path:
    data = policies["sensitivity"]
    pivot = data.pivot(index="costo_marketing", columns="descuento", values="ltv_optimo")
    costs = pivot.index.to_numpy(dtype=float)
    discounts = pivot.columns.to_numpy(dtype=float)

    fig = go.Figure(
        data=[
            go.Surface(
                x=discounts,
                y=costs,
                z=pivot.to_numpy(),
                colorscale="Tealrose",
                colorbar={"title": "LTV óptimo (USD)"},
                contours={
                    "z": {"show": True, "usecolormap": True, "highlightcolor": "#E0A526"}
                },
            )
        ]
    )
    fig.add_trace(
        go.Scatter3d(
            x=[0.03],
            y=[2.0],
            z=[float(pivot.loc[2.0, 0.03])],
            mode="markers+text",
            text=["Caso del paper"],
            textposition="top center",
            marker={"size": 6, "color": "#E0A526", "line": {"color": "white", "width": 1}},
            showlegend=False,
        )
    )
    fig.update_layout(
        title={
            "text": "LTV óptimo según costo de marketing y tasa de descuento",
            "x": 0.02,
            "font": {"size": 18, "color": NAVY},
        },
        scene={
            "xaxis_title": "Tasa de descuento d",
            "yaxis_title": "Costo M (USD)",
            "zaxis_title": "LTV óptimo (USD)",
            "camera": {"eye": {"x": 1.5, "y": -1.6, "z": 0.9}},
        },
        template="plotly_white",
        margin={"l": 0, "r": 0, "t": 70, "b": 0},
        width=1000,
        height=680,
    )
    ensure_output_dirs()
    path = FIGURES_DIR / "f11_superficie_ltv.html"
    fig.write_html(path, include_plotlyjs="cdn")
    return path


def build_all_figures(
    reproduction: dict[str, Any],
    policies: dict[str, Any],
    montecarlo: dict[str, Any],
) -> dict[str, Any]:
    """Genera todas las figuras del proyecto."""
    setup_style()
    outputs: dict[str, Any] = {}
    outputs["f01"] = plot_jane_doe(reproduction)
    outputs["f02"] = plot_value_heatmap(policies)
    outputs["f03"] = plot_policy_iteration(policies)
    outputs["f04"] = plot_cost_sweep(policies)
    outputs["f05"] = plot_policy_comparison(policies)
    outputs["f06"] = plot_monte_carlo(montecarlo)
    outputs["f07"] = plot_cohort_curves(montecarlo)
    outputs["f08"] = plot_trajectories(montecarlo)
    outputs["f09"] = plot_sensitivity(policies)
    outputs["f10"] = plot_repurchase(policies)
    outputs["f11"] = plot_surface_html(policies)
    return outputs
