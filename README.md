# Relaciones cliente–empresa como cadenas de Markov

Implementación en Python del modelo de **Pfeifer y Carraway (2000)** para calcular el valor de vida del cliente (LTV) y optimizar la política de contacto de una empresa de catálogo. El proyecto reproduce los ejemplos del paper, extiende el análisis con barridos de sensibilidad, simulación Monte Carlo de clientes individuales y genera tablas y figuras listas para el informe.

> Trabajo desarrollado para la materia **Procesos Estocásticos**. El informe escrito y las diapositivas se apoyan en los resultados y en la explicación del algoritmo que están en este repositorio.

---

## 1. Problema

Una empresa de catálogo contacta periódicamente a sus clientes. Cada contacto cuesta dinero y solo una fracción de los clientes responde comprando. La empresa necesita decidir **a quién seguir contactando y cuándo abandonar** una relación que ya no es rentable. El reto es que el valor de un cliente no es solo la compra de este periodo: depende de la probabilidad de que vuelva a comprar en el futuro, y esa probabilidad cambia con la **recencia** (tiempo desde la última compra) y la **frecuencia** (número de compras acumuladas).

El modelo representa la relación como una cadena de Markov con estados $(r,f)$, donde $r$ es la recencia y $f$ la frecuencia, más un estado absorbente de “ex cliente”. Con probabilidades de recompra $p_{r,f}$, una contribución neta $NC$ por compra, un costo de marketing $M$ y una tasa de descuento $d$, se calcula el LTV esperado y se busca la política de cortes por frecuencia que maximiza ese valor.

## 2. Preguntas de investigación

1. ¿Cuál es el LTV esperado de un cliente que acaba de comprar bajo la política actual de la empresa, y cuánto de ese valor proviene de la compra inicial y cuánto de los flujos futuros?
2. ¿Qué política de contacto por recencia y frecuencia maximiza el LTV y cuánto valor se pierde al mantener la política actual?
3. ¿Cómo cambian el LTV y la política óptima cuando aumentan el costo de marketing o la tasa de descuento?
4. ¿Cómo se distribuye el LTV entre clientes individuales, más allá del promedio, y cuál es la probabilidad de que un cliente siga activo después de varios periodos?
5. ¿Qué tan sensible es el LTV a mejoras en las probabilidades de recompra?

## 3. Qué hace el proyecto

- **Reproduce** el ejemplo de Jane Doe y el caso de la empresa de catálogo del paper, con validación numérica.
- **Construye** la cadena de 121 estados y evalúa políticas de corte.
- **Optimiza** la política de contacto con un proceso de decisión de Markov (mejora de política de Howard).
- **Barre** el costo de marketing, la tasa de descuento y las probabilidades de recompra.
- **Simula** 20 000 clientes individuales para obtener la distribución del LTV, la supervivencia de la cohorte y trayectorias de recencia y frecuencia.
- **Genera** tablas CSV, figuras PNG/PDF y una superficie interactiva en HTML.

## 4. Resultados principales

### Reproducción del paper

El ejemplo de Jane Doe se reproduce con error menor a \$0.001. En el caso del catálogo, el error absoluto máximo es **\$0.121** y el error relativo máximo es **0.16 %**, atribuible al redondeo de la tabla de probabilidades publicada a tres decimales. La política óptima coincide con la del paper.

| Caso | Paper (USD) | Calculado (USD) |
|---|---:|---:|
| Jane Doe, T=4, r=1 | 50.115 | 50.115 |
| Jane Doe, T = ∞, r=1 | 52.320 | 52.320 |
| Catálogo, M = 1 USD, política actual | 89.264 | 89.383 |
| Catálogo, M = 2 USD, política actual | 69.470 | 69.580 |
| Catálogo, M = 2 USD, política óptima (9,12,15,16,17) | 74.523 | 74.596 |

### Valor y política óptima

Con $NC=60$, $d=3\%$ y $M=2$ (valores en USD), la política actual $(24,24,24,24,24)$ obtiene un LTV de **\$69.58**. La política óptima

$$
(9,12,15,16,17)
$$

obtiene **\$74.60**, una ganancia de **\$5.02 por cliente (7.2 %)**. La empresa debería dejar de contactar a los clientes de frecuencia 1 después de la recencia 9, a los de frecuencia 2 después de la 12, y así sucesivamente; los clientes más frecuentes justifican más intentos.

Con $M=1$ USD la política óptima es $(23,24,24,24,24)$ y la ganancia es casi nula (\$0.005). El valor de optimizar aparece cuando el costo de contacto es alto: con $M=4$ USD y $d=3\%$, la política actual destruye valor (LTV \$29.97) y la óptima lo lleva a **\$63.61**, una mejora de **112 %**.

![LTV y política óptima según el costo de marketing](results/figures/f04_ltv_vs_costo.png)

### Distribución individual y simulación

La simulación de 20 000 clientes bajo la política óptima produce un LTV medio de **\$74.88**, consistente con el valor analítico de \$74.60 ($z=0.75$). La distribución combina una masa del **63.6 %** en el valor mínimo con una cola derecha larga:

- mediana: **\$44.20**, igual al percentil 5;
- percentil 95: **\$189.90**;
- **63.6 %** de los clientes no realiza ninguna compra futura y se queda en el mínimo (**63.5 %** en la simulación);
- vida activa media: **13.79 periodos** en la simulación (**13.73** analíticos);
- compras totales medias: **1.76** (incluida la compra inicial).

El mínimo analítico es **\$44.196** y coincide con la mediana y el percentil 5 precisamente porque el 63.6 % no compra nunca más y la política lo abandona en recencia 10. El promedio esconde una heterogeneidad enorme: una minoría de clientes de alta frecuencia explica buena parte del valor. Por eso la política óptima protege a los clientes valiosos y corta antes a los de baja frecuencia.

![Distribución del LTV por cliente](results/figures/f06_distribucion_ltv.png)

### Sensibilidad

- El LTV óptimo cae de \$110.15 a \$62.50 en la malla de costo y descuento analizada.
- Un aumento de **10 %** en las probabilidades de recompra eleva el LTV óptimo **6.8 %**; una reducción de 10 % lo baja 5.5 %. La retención es una palanca de valor de primer orden.
- A mayor costo de marketing, los cortes óptimos se vuelven más agresivos: la empresa debe dejar de insistir antes.

## 5. Estructura del repositorio

```text
.
├── data/
│   └── raw/
│       ├── probabilidades_recompra.csv   # Tabla 1 del paper
│       └── README.md
├── docs/
│   └── algoritmo.md                      # Explicación lista para el informe
├── presentation/
│   ├── presentacion.qmd                  # Fuente Quarto/reveal.js
│   ├── presentacion.html                 # Presentación autocontenida
│   ├── presentacion.pdf                  # Versión PDF (12 diapositivas)
│   ├── styles.css
│   ├── R/                                # Figuras con ggplot2
│   ├── figures/
│   └── Guión.md                          # Guión y preguntas
├── results/
│   ├── figures/                          # PNG, PDF y HTML interactivo
│   ├── tables/                           # Tablas CSV
│   ├── resumen.json                      # Métricas principales
│   └── README.md                         # Índice y análisis de resultados
├── scripts/
│   ├── run_all.py
│   ├── reproduce_paper.py
│   ├── run_experiments.py
│   └── run_simulation.py
├── src/mcm/
│   ├── chains.py
│   ├── recency.py
│   ├── catalog.py
│   ├── simulation.py
│   ├── experiments.py
│   └── plots.py
├── tests/
├── Makefile
├── pyproject.toml
└── requirements.txt
```

## 6. Instalación y ejecución

Requiere Python 3.11 o superior. La forma recomendada es con [`uv`](https://docs.astral.sh/uv/):

```bash
uv venv --python 3.12 .venv
uv pip install -e ".[dev]"
```

También se puede usar `venv` y `pip`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pip install -e .
```

Ejecutar todo el pipeline:

```bash
make all
# equivalente a: .venv/bin/python scripts/run_all.py
```

Ejecutar solo una parte:

```bash
make reproduce    # ejemplos del paper y validación
make experiments  # barridos, políticas y figuras
make simulate     # Monte Carlo y figuras de la cohorte
```

Pruebas:

```bash
make test
# o: .venv/bin/python -m pytest
```

## 7. Presentación

La presentación está en [`presentation/`](presentation/) y se construye con **R, ggplot2 y Quarto/reveal.js**. Son 12 diapositivas con las mismas ideas del paper, pero apoyadas en gráficas:

- [`presentacion.html`](presentation/presentacion.html): presentación autocontenida para abrir en el navegador.
- [`presentacion.pdf`](presentation/presentacion.pdf): versión PDF de 12 diapositivas.
- [`presentacion.qmd`](presentation/presentacion.qmd): fuente editable.
- El **guión de exposición** está en la carpeta [`presentation/`](presentation/), dividido en 3 partes, con diálogos y posibles preguntas del profesor.

Para regenerarla:

```bash
make presentation
```

Requiere R con `ggplot2`, `dplyr`, `tidyr`, `readr`, `scales`, `patchwork` y `knitr`, además de Quarto y Chrome/Chromium para el PDF. El detalle está en [`presentation/README.md`](presentation/README.md).

## 8. Resultados generados

- `results/tables/t01_jane_doe_horizontes.csv`: valor de Jane Doe para horizontes 0–10 y horizonte infinito.
- `results/tables/t02_validacion_paper.csv`: comparación detallada paper vs. implementación.
- `results/tables/t03_politicas_catalogo.csv`: políticas representativas y su LTV.
- `results/tables/t04_iteracion_politicas.csv`: traza del algoritmo de mejora.
- `results/tables/t05_barrido_costo.csv`: LTV actual y óptimo para 13 costos.
- `results/tables/t06_comparacion_politicas.csv`: comparación con heurísticas.
- `results/tables/t07_resumen_montecarlo.csv`: validación de la simulación.
- `results/tables/t08_sensibilidad_costo_descuento.csv`: malla costo × descuento.
- `results/tables/t09_barrido_probabilidades.csv`: sensibilidad a la recompra.
- `results/tables/t10` y `t11`: grids de valor por estado (actual y óptimo).
- `results/tables/t12` y `t13`: trayectorias de muestra y curvas de cohorte.
- `results/tables/t14`: distribución binned del LTV individual para la presentación en R.
- `results/figures/f01`–`f10`: figuras en PNG y PDF; `f11`: superficie 3D interactiva en HTML.

El índice completo, con pies de figura e interpretación, está en [`results/README.md`](results/README.md). La explicación del algoritmo para pegar en el informe está en [`docs/algoritmo.md`](docs/algoritmo.md).

## 9. Metodología en breve

1. **Estado**: $(r,f)$ para clientes activos; estado absorbente “ex cliente”. Para el catálogo, 121 estados.
2. **Transición**: con probabilidad $p_{r,f}$ el cliente compra y pasa a $(1,\min(f+1,5))$; con $1-p_{r,f}$ avanza en recencia o se convierte en ex cliente.
3. **Recompensa**: $NC-M$ en recencia 1, $-M$ en recencias mayores, 0 al abandonar.
4. **LTV**: $V=(I-\gamma P)^{-1}R$, con $\gamma=1/(1+d)$; para horizonte finito, $V_T=\sum_{t=0}^{T}\gamma^tP^tR$.
5. **Optimización**: mejora de política sobre las decisiones contactar/abandonar; se evalúa $V^\pi$ y se actualiza con $Q^\pi(s,\text{contactar})=R_s+\gamma\sum_{s'}P_{s,s'}V^\pi(s')$.
6. **Validación**: comparación con los valores publicados y pruebas automatizadas.
7. **Simulación**: Monte Carlo de 20 000 clientes para la distribución individual, la supervivencia y las compras por periodo.

## 10. Limitaciones y trabajo futuro

El modelo asume probabilidades estacionarias, ausencia de competencia, neutralidad al riesgo y una decisión binaria de contacto. La tabla de probabilidades está agregada y redondeada. Como extensiones: estimar $p_{r,f}$ con datos transaccionales propios, ampliar el estado a RFM completo, permitir varias acciones o canales, incorporar restricciones presupuestales y usar aprendizaje por refuerzo para adaptar la política con datos en línea. El detalle está en la sección 8 de [`docs/algoritmo.md`](docs/algoritmo.md).

## 11. Referencia

Pfeifer, P. E., & Carraway, R. L. (2000). *Modeling Customer Relationships as Markov Chains*. Journal of Interactive Marketing, 14(2), 43–55.

---

**Autores:** Carlos Ernesto Araújo Romero · Alhim Zahir Velasquez Giraldo · Samuel Gerard Alape Hastamorir · Procesos Estocásticos
