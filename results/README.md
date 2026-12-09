# Resultados del proyecto

Este directorio contiene las tablas, figuras y el resumen numérico generados por el pipeline. Todos los resultados corresponden a los parámetros del caso de estudio del paper, salvo que se indique otra cosa:

- Contribución neta por compra: $NC=60$ USD.
- Tasa de descuento: $d=3\%$ por periodo.
- Costo de marketing: $M=2$ USD por periodo (el caso base del paper).
- Estados: recencia $1,\dots,24$, frecuencia $1,\dots,5$, más “ex cliente” (121 estados).
- Simulación: 20 000 clientes, semilla 2026.

Para regenerar todo:

```bash
make all
```

Las cifras exactas están en `resumen.json`. Los valores de la simulación pueden cambiar si se modifica la semilla; las tablas y figuras de este repositorio corresponden a la semilla 2026.

---

## 1. Validación frente al paper

El ejemplo de Jane Doe se reproduce con error menor a \$0.001. El caso del catálogo presenta un error absoluto máximo de **\$0.121** y un error relativo máximo de **0.16 %**, atribuible a que la tabla de probabilidades del paper está redondeada a tres decimales. La política óptima coincide con la reportada: $(9,12,15,16,17)$.

| Caso | Paper (USD) | Calculado (USD) | Diferencia (USD) |
|---|---:|---:|---:|
| Jane Doe, T=4, r=1 | 50.115 | 50.115 | 0.000 |
| Jane Doe, T = ∞, r=1 | 52.320 | 52.320 | 0.000 |
| Jane Doe, corte en r=4, r=1 | 53.149 | 53.149 | 0.000 |
| Catálogo, M = 1 USD, actual | 89.264 | 89.383 | 0.119 |
| Catálogo, M = 1 USD, óptima | 89.267 | 89.388 | 0.121 |
| Catálogo, M = 2 USD, actual | 69.470 | 69.580 | 0.110 |
| Catálogo, M = 2 USD, (3,6,9,12,14) | 71.487 | 71.524 | 0.037 |
| Catálogo, M = 2 USD, (8,12,15,16,17) | 74.519 | 74.586 | 0.067 |
| Catálogo, M = 2 USD, óptima | 74.523 | 74.596 | 0.073 |

La tabla completa de validación está en [`tables/t02_validacion_paper.csv`](tables/t02_validacion_paper.csv).

---

## 2. Jane Doe: horizonte finito e infinito

El valor presente converge rápidamente al valor de horizonte infinito. Con $T=4$ el LTV desde recencia 1 es \$50.115; con horizonte infinito es \$52.320. La diferencia (\$2.205) es el valor de los flujos posteriores al periodo 4. La política de cortar en recencia 4 eleva el LTV a \$53.149, porque evita gastar en un cliente con valor esperado negativo en ese estado.

![Figura 1](figures/f01_convergencia_jane_doe.png)

**Figura 1.** Convergencia del valor presente al horizonte infinito para Jane Doe. Las líneas continuas son los valores $V_T(r)$ para $T=0,\dots,10$; las punteadas, el valor de horizonte infinito. El ejemplo del paper corresponde a $T=4$. La tabla asociada es [`tables/t01_jane_doe_horizontes.csv`](tables/t01_jane_doe_horizontes.csv).

---

## 3. Valor por estado y política óptima en el catálogo

Bajo la política actual $(24,24,24,24,24)$, el cliente que acaba de comprar tiene un LTV de **\$69.58**: \$60 de la compra inicial y \$9.58 de flujos futuros. El mapa de valor muestra que los estados de baja frecuencia y alta recencia tienen valor negativo: contactarlos destruye valor.

![Figura 2](figures/f02_mapa_valor_actual.png)

**Figura 2.** LTV esperado por estado $(r,f)$ bajo la política actual, con $M=2$ USD. El rojo indica valor negativo y el azul/verde valor positivo. La línea blanca marca el último estado que contacta la política óptima; por encima de esa frontera, el cliente ya no debería recibir más contactos. Datos: [`tables/t10_valor_estados_actual.csv`](tables/t10_valor_estados_actual.csv) y, para la política óptima, [`tables/t11_valor_estados_optimo.csv`](tables/t11_valor_estados_optimo.csv).

El algoritmo de mejora de política parte de la política actual y la mejora en tres pasos:

$$
(24,24,24,24,24)\to(3,6,9,12,14)\to(8,12,15,16,17)\to(9,12,15,16,17),
$$

con LTV $69.580\to71.524\to74.586\to74.596$. La ganancia total es **\$5.016 por cliente (7.2 %)**. La política óptima contacta hasta recencia 9 a los clientes de frecuencia 1, hasta 12 a los de frecuencia 2, y hasta 17 a los de frecuencia 5. Es decir, **la empresa debe ser más paciente con los clientes que ya han comprado más veces**.

![Figura 3](figures/f03_iteracion_politicas.png)

**Figura 3.** Izquierda: evolución del LTV evaluado en cada iteración para $M=1$ USD y $M=2$ USD. Derecha: evolución de los cinco cortes de recencia para $M=2$ USD. La tabla de la traza es [`tables/t04_iteracion_politicas.csv`](tables/t04_iteracion_politicas.csv).

---

## 4. Efecto del costo de marketing

Cuando el contacto es barato, la política actual ya es casi óptima: con $M=1$ USD la ganancia de optimizar es \$0.005. A medida que el costo sube, la política actual se vuelve cada vez más costosa y la optimización gana relevancia. Con $M=4$ USD y $d=3\%$:

- política actual: LTV **\$29.97**;
- política óptima: LTV **\$63.61**;
- ganancia: **\$33.64 por cliente (112 %)**.

La política óptima corta antes a todos los clientes, pero sobre todo a los de baja frecuencia: con $M=4$ USD los cortes son $(2,3,4,5,6)$. El mensaje gerencial es claro: **el costo de contacto no solo reduce el LTV; cambia radicalmente a quién vale la pena contactar**.

![Figura 4](figures/f04_ltv_vs_costo.png)

**Figura 4.** Izquierda: LTV de la política actual y de la política óptima para distintos costos de marketing. El área sombreada es la ganancia de optimizar. Derecha: cortes óptimos por frecuencia. La línea vertical marca el caso del paper ($M=2$ USD). Datos: [`tables/t05_barrido_costo.csv`](tables/t05_barrido_costo.csv).

---

## 5. Comparación con heurísticas

La política óptima supera a las heurísticas de corte uniforme y a las políticas intermedias del paper. Con $M=2$ USD:

| Política | LTV (USD) | Ganancia vs. actual (USD) |
|---|---:|---:|
| Óptima (9,12,15,16,17) | 74.60 | +5.02 (7.2 %) |
| Cuasi-óptima (8,12,15,16,17) | 74.59 | +5.01 (7.2 %) |
| Escalonada (6,9,12,15,18) | 74.18 | +4.60 (6.6 %) |
| Uniforme 12 | 74.06 | +4.48 (6.4 %) |
| Uniforme 6 | 73.33 | +3.75 (5.4 %) |
| Intermedia (3,6,9,12,14) | 71.52 | +1.94 (2.8 %) |
| Actual (24,24,24,24,24) | 69.58 | — |

Una heurística sencilla como “contactar hasta recencia 12” captura la mayor parte de la ganancia, pero la política óptima aún aporta \$0.53 adicionales por cliente. La tabla completa, con compras y vida activa esperadas, está en [`tables/t06_comparacion_politicas.csv`](tables/t06_comparacion_politicas.csv).

![Figura 5](figures/f05_comparacion_politicas.png)

**Figura 5.** Comparación del LTV de distintas políticas de contacto con $M=2$ USD. La política actual aparece en gris y la óptima en verde.

---

## 6. Distribución individual del LTV

El LTV promedio es \$74.88 en la simulación, consistente con el valor analítico de \$74.60 ($z=0.75$, error estándar \$0.38). Sin embargo, el promedio esconde una heterogeneidad enorme:

- mediana: **\$44.20**;
- percentil 5: **\$44.20**;
- percentil 95: **\$189.90**;
- **63.6 %** de los clientes no realiza ninguna compra futura y se queda en el mínimo (**63.5 %** en la simulación);
- vida activa media: **13.79 periodos** en la simulación (**13.73** analíticos);
- compras totales medias: **1.76** (incluida la compra inicial).

El mínimo analítico es **\$44.196** y coincide con la mediana y el percentil 5 porque el 63.6 % no compra nunca más y la política lo abandona en recencia 10. La distribución combina esa masa en el mínimo con una cola derecha larga: una minoría de clientes de alta frecuencia explica una parte desproporcionada del valor. Esto justifica una política diferenciada por frecuencia y explica por qué el promedio puede ser una métrica engañosa para decisiones de contacto.

![Figura 6](figures/f06_distribucion_ltv.png)

**Figura 6.** Distribución del valor presente por cliente bajo la política óptima ($M=2$ USD, 20 000 clientes). El pico en \$44.20 concentra al 63.6 % de los clientes (63.5 % simulado). La línea roja es la media simulada, la punteada ámbar el LTV analítico y la punteada gris la mediana. La banda sombreada va del percentil 5 al 95. Datos: [`tables/t07_resumen_montecarlo.csv`](tables/t07_resumen_montecarlo.csv).

---

## 7. Dinámica de la cohorte y trayectorias

La política óptima mantiene activos a menos clientes y durante menos tiempo: según el cálculo analítico, la vida activa media baja de 31.90 a 13.73 periodos y las compras esperadas de 2.24 a 1.76. Aun así, el LTV sube, porque se eliminan los contactos con valor esperado negativo. La curva de supervivencia de la política óptima cae antes —hasta 0.364 en el periodo 9—, pero la empresa gana valor al concentrar el presupuesto en los clientes con mayor probabilidad de recompra.

![Figura 7](figures/f07_supervivencia_compras.png)

**Figura 7.** Izquierda: probabilidad de que un cliente siga activo al inicio de cada periodo. Derecha: compras esperadas por cliente en cada periodo. La política óptima reduce la supervivencia y las compras, pero aumenta el valor presente porque recorta los contactos no rentables. Datos: [`tables/t13_curvas_cohorte.csv`](tables/t13_curvas_cohorte.csv).

![Figura 8](figures/f08_trayectorias.png)

**Figura 8.** Trayectorias simuladas de 20 clientes bajo la política óptima. Izquierda: recencia (1 = compró en el periodo anterior; 25 = ex cliente). Derecha: frecuencia (se satura en 5). Se observan compras que reinician la recencia y clientes que se pierden después de varios periodos sin comprar. Datos: [`tables/t12_trayectorias_muestra.csv`](tables/t12_trayectorias_muestra.csv).

---

## 8. Sensibilidad

### Costo y tasa de descuento

Se evaluaron 13 costos y 7 tasas de descuento (91 combinaciones). El LTV óptimo va de **\$62.50** a **\$110.15**. A mayor costo o mayor descuento, el LTV cae y la política óptima se vuelve más agresiva. La superficie interactiva permite explorar la malla completa.

![Figura 9](figures/f09_sensibilidad_costo_descuento.png)

**Figura 9.** LTV óptimo en función del costo de marketing y la tasa de descuento. La estrella marca el caso del paper ($M=2$ USD, $d=3\%$). Datos: [`tables/t08_sensibilidad_costo_descuento.csv`](tables/t08_sensibilidad_costo_descuento.csv).

Abrir la superficie 3D interactiva: [`figures/f11_superficie_ltv.html`](figures/f11_superficie_ltv.html). El archivo carga Plotly desde un CDN, por lo que requiere conexión a internet; la versión estática equivalente es la Figura 9.

### Probabilidades de recompra

Un aumento de 10 % en las probabilidades de recompra eleva el LTV óptimo **6.8 %**; una reducción de 10 % lo baja **5.5 %**. La retención es una palanca de valor de primer orden: pequeñas mejoras en la probabilidad de recompra tienen un efecto económico mayor que muchos ajustes de la política de contacto.

![Figura 10](figures/f10_probabilidades_recompra.png)

**Figura 10.** Izquierda: LTV actual y óptimo al escalar las probabilidades de recompra. Derecha: cambio porcentual del LTV óptimo respecto al escenario base. Datos: [`tables/t09_barrido_probabilidades.csv`](tables/t09_barrido_probabilidades.csv).

---

## 9. Índice de tablas

| Archivo | Contenido |
|---|---|
| [`t01_jane_doe_horizontes.csv`](tables/t01_jane_doe_horizontes.csv) | Valores de Jane Doe para horizontes 0–10 y horizonte infinito. |
| [`t02_validacion_paper.csv`](tables/t02_validacion_paper.csv) | Comparación detallada paper vs. implementación (21 filas). |
| [`t03_politicas_catalogo.csv`](tables/t03_politicas_catalogo.csv) | Políticas representativas para M = 1 USD y M = 2 USD, con LTV y métricas. |
| [`t04_iteracion_politicas.csv`](tables/t04_iteracion_politicas.csv) | Traza del algoritmo de mejora de política. |
| [`t05_barrido_costo.csv`](tables/t05_barrido_costo.csv) | LTV actual y óptimo, cortes y métricas para 13 costos. |
| [`t06_comparacion_politicas.csv`](tables/t06_comparacion_politicas.csv) | Comparación con heurísticas a M = 2 USD. |
| [`t07_resumen_montecarlo.csv`](tables/t07_resumen_montecarlo.csv) | Validación analítica vs. simulación. |
| [`t08_sensibilidad_costo_descuento.csv`](tables/t08_sensibilidad_costo_descuento.csv) | Malla costo × descuento (91 filas). |
| [`t09_barrido_probabilidades.csv`](tables/t09_barrido_probabilidades.csv) | Sensibilidad a las probabilidades de recompra. |
| [`t10_valor_estados_actual.csv`](tables/t10_valor_estados_actual.csv) | Grid 24 × 5 de LTV bajo la política actual. |
| [`t11_valor_estados_optimo.csv`](tables/t11_valor_estados_optimo.csv) | Grid 24 × 5 de LTV bajo la política óptima. |
| [`t12_trayectorias_muestra.csv`](tables/t12_trayectorias_muestra.csv) | 20 trayectorias simuladas (cliente, periodo, recencia, frecuencia, activo). |
| [`t13_curvas_cohorte.csv`](tables/t13_curvas_cohorte.csv) | Supervivencia y compras por periodo para ambas políticas. |
| [`t14_distribucion_ltv.csv`](tables/t14_distribucion_ltv.csv) | Distribución binned del LTV individual (52 bins) para las gráficas de la presentación. |

## 10. Índice de figuras

| Figura | Archivo | Tema |
|---|---|---|
| 1 | [`f01_convergencia_jane_doe.png`](figures/f01_convergencia_jane_doe.png) | Convergencia del valor presente. |
| 2 | [`f02_mapa_valor_actual.png`](figures/f02_mapa_valor_actual.png) | Mapa de valor por estado. |
| 3 | [`f03_iteracion_politicas.png`](figures/f03_iteracion_politicas.png) | Mejora de política y evolución de cortes. |
| 4 | [`f04_ltv_vs_costo.png`](figures/f04_ltv_vs_costo.png) | LTV y política óptima vs. costo. |
| 5 | [`f05_comparacion_politicas.png`](figures/f05_comparacion_politicas.png) | Comparación con heurísticas. |
| 6 | [`f06_distribucion_ltv.png`](figures/f06_distribucion_ltv.png) | Distribución individual del LTV. |
| 7 | [`f07_supervivencia_compras.png`](figures/f07_supervivencia_compras.png) | Supervivencia y compras de la cohorte. |
| 8 | [`f08_trayectorias.png`](figures/f08_trayectorias.png) | Trayectorias de recencia y frecuencia. |
| 9 | [`f09_sensibilidad_costo_descuento.png`](figures/f09_sensibilidad_costo_descuento.png) | Sensibilidad costo × descuento. |
| 10 | [`f10_probabilidades_recompra.png`](figures/f10_probabilidades_recompra.png) | Sensibilidad a la recompra. |
| 11 | [`f11_superficie_ltv.html`](figures/f11_superficie_ltv.html) | Superficie 3D interactiva (Plotly). |

Todas las figuras estáticas (1–10) están también en PDF en la misma carpeta, con el mismo nombre; la Figura 11 es interactiva en HTML.

---

## 11. Nota sobre la reproducibilidad

- Las tablas y figuras se generan con `make all`.
- La simulación usa `numpy.random.default_rng(2026)`.
- Los valores analíticos no dependen de la semilla.
- Las pequeñas diferencias con el paper no son un error de implementación: provienen de la tabla de probabilidades redondeada a tres decimales. Las pruebas automatizadas aceptan una tolerancia de \$0.2 en el caso del catálogo y de \$0.01 en Jane Doe.
