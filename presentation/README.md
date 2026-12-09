# Presentación en R y Quarto

**Autores:** Carlos Ernesto Araújo Romero · Alhim Zahir Velasquez Giraldo · Samuel Gerard Alape Hastamorir

Presentación de 12 diapositivas construida con **R + Quarto/reveal.js**. Las figuras se generan con **ggplot2** a partir de los resultados del proyecto; el guión de exposición está en [`Guión.md`](Guión.md).

## Archivos

| Archivo | Contenido |
|---|---|
| `presentacion.qmd` | Fuente de la presentación (Quarto/reveal.js). |
| `styles.css` | Tema visual: colores, tarjetas, tipografía y layout. |
| `R/theme.R` | Paleta y tema compartido de ggplot2. |
| `R/make_figures.R` | Genera las 8 figuras de la presentación desde `results/tables`. |
| `figures/` | Figuras PNG usadas en las diapositivas. |
| `presentacion.html` | Presentación autocontenida (abrir en el navegador). |
| `presentacion.pdf` | Versión PDF de 12 diapositivas. |
| `export_pdf.sh` | Exporta el HTML a PDF con Chrome headless. |
| `Guión.md` | Guión dividido en 3 partes, con diálogos y preguntas. |

## Requisitos

- R 4.x con `ggplot2`, `dplyr`, `tidyr`, `readr`, `scales`, `patchwork` y `knitr`.
- Quarto 1.4 o superior.
- Google Chrome o Chromium (solo para exportar el PDF).

## Construir

Desde la raíz del repositorio:

```bash
make presentation
```

O manualmente:

```bash
cd presentation
Rscript R/make_figures.R
quarto render presentacion.qmd
./export_pdf.sh
```

`quarto render` genera `presentacion.html`; `export_pdf.sh` lo imprime a PDF con Chrome usando `?print-pdf`. Si Chrome no está disponible, la presentación HTML sigue siendo completamente funcional.

## Estructura de la exposición

- **Parte 1:** diapositivas 1–4. Problema, modelo y validación.
- **Parte 2:** diapositivas 5–7. Política óptima, algoritmo y costo.
- **Parte 3:** diapositivas 8–12. Distribución, cohorte, sensibilidad y conclusiones.

Los detalles, diálogos y posibles preguntas están en [`Guión.md`](Guión.md).
