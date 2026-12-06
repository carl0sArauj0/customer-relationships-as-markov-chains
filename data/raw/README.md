# Datos de entrada

## `probabilidades_recompra.csv`

Probabilidades de recompra por recencia y frecuencia del ejemplo de la empresa de catálogo del paper:

> Pfeifer, P. E., & Carraway, R. L. (2000). *Modeling Customer Relationships as Markov Chains*. Journal of Interactive Marketing, 14(2), 43–55. Tabla 1, p. 51.

El PDF del paper no se redistribuye en este repositorio; la tabla se transcribió únicamente con fines académicos.

- **Filas (`recency`)**: recencia \(r = 1, \dots, 24\), número de periodos (catálogos) desde la última compra.
- **Columnas (`f1`–`f5`)**: frecuencia \(f = 1, \dots, 5\), número de compras acumuladas. La frecuencia 5 representa “5 o más”.
- Cada celda es \(p_{r,f}\): probabilidad de que un cliente compre al final de un periodo, dado que se encuentra en el estado \((r,f)\).

### Nota de transcripción

La tabla del paper está publicada con tres decimales. Esa precisión es suficiente para reproducir las conclusiones y las políticas óptimas, pero no para replicar los valores monetarios dígito a dígito: las diferencias observadas son inferiores a **\$0.2** (alrededor del 0.2 %). El detalle se documenta en `results/README.md` y en la tabla `t02_validacion_paper.csv`.

### Cómo usar datos propios

Basta con reemplazar este CSV por otro con la misma estructura (24 filas × 5 columnas de probabilidades, o ajustar `recency_max` y `frequency_max` en `CatalogModel`). Las probabilidades deben estar en \([0,1]\). El resto del pipeline (LTV, optimización de políticas, simulación y figuras) se ejecuta sin cambios.
