# Genera todas las figuras de la presentación a partir de los CSV del proyecto.
source("R/theme.R")

data_dir <- file.path("..", "results", "tables")
read_tbl <- function(name) read_csv(file.path(data_dir, name), show_col_types = FALSE)

# ---------------------------------------------------------------------------
# 1. Diagrama de transiciones desde un estado (r, f)
# ---------------------------------------------------------------------------
nodes <- tibble(
  x = c(0, 2.7, 2.7, 2.7),
  y = c(0, 1.5, -1.2, -2.9),
  label = c("(r, f)", "(1, min(f+1, 5))", "(r+1, f)", "ex cliente"),
  tipo = c("activo", "compra", "avance", "absorbente")
)

edges <- tibble(
  x = c(0, 0, 2.7),
  y = c(0, 0, -1.2),
  xend = c(2.35, 2.35, 2.7),
  yend = c(1.28, -1.0, -2.55)
)

edge_labels <- tibble(
  x = c(1.05, 1.05, 3.25),
  y = c(1.0, -0.65, -1.85),
  label = c("p[r,f]", "1 - p[r,f]", "r == 24")
)

p_trans <- ggplot() +
  geom_segment(
    data = edges,
    aes(x = x, y = y, xend = xend, yend = yend),
    colour = pal["gray"], linewidth = 0.9,
    arrow = arrow(length = unit(0.16, "inches"), type = "closed")
  ) +
  geom_label(
    data = nodes,
    aes(x = x, y = y, label = label, fill = tipo),
    size = 4.4, linewidth = 0.3, label.padding = unit(0.5, "lines"),
    colour = pal["navy"], family = "Lato"
  ) +
  geom_text(
    data = edge_labels,
    aes(x = x, y = y, label = label),
    parse = TRUE, size = 3.7, colour = "#374151", family = "Lato"
  ) +
  annotate(
    "text", x = 0.1, y = -3.55,
    label = "120 estados activos + 1 estado absorbente",
    hjust = 0, size = 3.3, colour = pal["gray"], family = "Lato"
  ) +
  scale_fill_manual(
    values = c(
      activo = "#E8F1F5", compra = "#D9EFEC",
      avance = "#F4F7F9", absorbente = "#F8E0E3"
    )
  ) +
  coord_cartesian(xlim = c(-0.7, 4.0), ylim = c(-3.9, 2.2)) +
  labs(
    title = "Transiciones desde un estado activo",
    subtitle = "La compra reinicia la recencia y aumenta la frecuencia"
  ) +
  theme_void(base_family = "Lato") +
  theme(
    plot.title = element_text(face = "bold", colour = pal["navy"], size = 16),
    plot.subtitle = element_text(colour = pal["gray"], size = 10.5),
    legend.position = "none",
    plot.margin = margin(12, 18, 8, 18)
  )
save_fig(p_trans, "fig_transiciones", width = 9, height = 5)

# ---------------------------------------------------------------------------
# 2. Jane Doe: convergencia al horizonte infinito
# ---------------------------------------------------------------------------
jane <- read_tbl("t01_jane_doe_horizontes.csv")
jane_inf <- jane %>% filter(horizonte == "infinito")
jane_fin <- jane %>%
  filter(horizonte != "infinito") %>%
  mutate(horizonte = as.numeric(horizonte)) %>%
  pivot_longer(starts_with("r="), names_to = "recencia", values_to = "valor")
jane_inf_long <- jane_inf %>%
  pivot_longer(starts_with("r="), names_to = "recencia", values_to = "valor")

p_jane <- ggplot(jane_fin, aes(horizonte, valor, colour = recencia)) +
  geom_hline(
    data = jane_inf_long,
    aes(yintercept = valor, colour = recencia),
    linetype = "dashed", linewidth = 0.55, alpha = 0.8
  ) +
  geom_line(linewidth = 1.1) +
  geom_point(size = 2.0) +
  geom_vline(xintercept = 4, linetype = "dotted", colour = pal["gray"]) +
  annotate(
    "text", x = 4.25, y = 45,
    label = "T = 4\n(ejemplo del paper)",
    hjust = 0, size = 3.1, colour = pal["gray"], family = "Lato"
  ) +
  scale_colour_manual(values = unname(pal[c("navy", "teal", "amber", "coral")])) +
  scale_y_continuous(labels = dollar_format(prefix = "$", accuracy = 1)) +
  scale_x_continuous(breaks = 0:10) +
  labs(
    title = "Convergencia del valor presente",
    subtitle = "Jane Doe · d = 20 %, NC = $40, M = $4 · líneas punteadas: horizonte infinito",
    x = "Horizonte T (periodos)",
    y = "Valor presente esperado"
  ) +
  theme_mcm() +
  theme(legend.position = "top")
save_fig(p_jane, "fig_jane_doe", width = 9, height = 5)

# ---------------------------------------------------------------------------
# 3. Mapa de valor por estado y frontera de la política óptima
# ---------------------------------------------------------------------------
valor <- read_tbl("t10_valor_estados_actual.csv") %>%
  pivot_longer(-recencia, names_to = "frecuencia", values_to = "ltv") %>%
  mutate(frecuencia = as.numeric(gsub("f", "", frecuencia)))

cortes <- tibble(
  frecuencia = 1:5,
  corte = c(9, 12, 15, 16, 17)
)

p_mapa <- ggplot(valor, aes(recencia, frecuencia, fill = ltv)) +
  geom_tile(colour = "white", linewidth = 0.45) +
  geom_point(
    data = cortes, aes(x = corte, y = frecuencia),
    inherit.aes = FALSE, shape = 21, size = 3.0,
    fill = "white", colour = pal["navy"], stroke = 1.0
  ) +
  geom_text(
    data = cortes, aes(x = corte, y = frecuencia, label = corte),
    inherit.aes = FALSE, nudge_y = 0.33, size = 2.8,
    colour = pal["navy"], family = "Lato"
  ) +
  scale_fill_gradient2(
    low = pal["coral"], mid = "white", high = pal["teal"],
    midpoint = 0, limits = c(-10, 100), oob = squish,
    labels = dollar_format(prefix = "$", accuracy = 1),
    name = "LTV (USD)"
  ) +
  scale_x_continuous(
    breaks = c(1, 5, 9, 12, 15, 17, 20, 24),
    expand = c(0, 0)
  ) +
  scale_y_continuous(
    breaks = 1:5, labels = paste("f =", 1:5),
    expand = c(0, 0)
  ) +
  labs(
    title = "LTV esperado por estado bajo la política actual",
    subtitle = "M = $2 · los puntos marcan el último estado que contacta la política óptima",
    x = "Recencia", y = NULL
  ) +
  theme_mcm(base_size = 12) +
  theme(
    legend.position = "right",
    legend.title = element_text(size = 9),
    panel.grid = element_blank()
  )
save_fig(p_mapa, "fig_mapa_valor", width = 10, height = 4.8)

# ---------------------------------------------------------------------------
# 4. Mejora de política: LTV por iteración y evolución de los cortes
# ---------------------------------------------------------------------------
trace <- read_tbl("t04_iteracion_politicas.csv")

p_iter_ltv <- ggplot(trace, aes(iteracion, ltv, colour = factor(costo_marketing))) +
  geom_line(linewidth = 1.0) +
  geom_point(size = 2.6) +
  geom_text(
    data = trace %>% filter(iteracion == max(iteracion)),
    aes(label = paste0("$", round(ltv, 2))),
    hjust = -0.1, vjust = -0.5, size = 2.9, show.legend = FALSE,
    family = "Lato"
  ) +
  scale_colour_manual(
    values = c("1" = unname(pal["teal"]), "2" = unname(pal["coral"])),
    labels = c("M = $1", "M = $2")
  ) +
  scale_y_continuous(labels = dollar_format(prefix = "$", accuracy = 1)) +
  scale_x_continuous(breaks = 0:3, limits = c(0, 3.6)) +
  labs(
    title = "Mejora iterativa del valor",
    subtitle = "Cada punto evalúa una política de cortes",
    x = "Iteración", y = "LTV de la política (USD)"
  ) +
  theme_mcm(base_size = 12) +
  coord_cartesian(clip = "off")

trace_cortes <- trace %>%
  filter(costo_marketing == 2) %>%
  mutate(politica_limpia = gsub("[()]", "", politica)) %>%
  separate(politica_limpia, into = paste0("c", 1:5), sep = ",\\s*", convert = TRUE) %>%
  select(iteracion, c1:c5) %>%
  pivot_longer(c1:c5, names_to = "frecuencia", values_to = "corte") %>%
  mutate(frecuencia = as.numeric(gsub("c", "", frecuencia)))

p_iter_cortes <- ggplot(
  trace_cortes, aes(iteracion, corte, colour = factor(frecuencia))
) +
  geom_line(linewidth = 1.0) +
  geom_point(size = 2.4) +
  scale_colour_manual(values = unname(pal[c("navy", "teal", "amber", "coral", "green")])) +
  scale_y_continuous(breaks = c(0, 5, 10, 15, 20, 24)) +
  scale_x_continuous(breaks = 0:3) +
  labs(
    title = "Evolución de los cortes (M = $2)",
    subtitle = "Última recencia contactada para cada frecuencia",
    x = "Iteración", y = "Corte de recencia"
  ) +
  theme_mcm(base_size = 12) +
  theme(legend.position = "top")

p_iter <- p_iter_ltv + p_iter_cortes + plot_layout(widths = c(1, 1.15))
save_fig(p_iter, "fig_iteracion", width = 12, height = 4.8)

# ---------------------------------------------------------------------------
# 5. Costo de marketing: LTV y política óptima
# ---------------------------------------------------------------------------
costo <- read_tbl("t05_barrido_costo.csv")
costo_long <- costo %>%
  select(costo_marketing, ltv_actual, ltv_optimo, c1:c5) %>%
  pivot_longer(-c(costo_marketing, ltv_actual, ltv_optimo),
               names_to = "frecuencia", values_to = "corte") %>%
  mutate(frecuencia = as.numeric(gsub("c", "", frecuencia)))

p_costo_ltv <- ggplot(costo, aes(costo_marketing)) +
  geom_ribbon(
    aes(ymin = ltv_actual, ymax = ltv_optimo),
    fill = pal["amber"], alpha = 0.18
  ) +
  geom_line(aes(y = ltv_actual, colour = "Actual"), linewidth = 1.1) +
  geom_line(aes(y = ltv_optimo, colour = "Óptima"), linewidth = 1.1) +
  geom_point(aes(y = ltv_actual, colour = "Actual"), size = 1.8) +
  geom_point(aes(y = ltv_optimo, colour = "Óptima"), size = 1.8) +
  geom_vline(xintercept = 2, linetype = "dotted", colour = pal["coral"]) +
  scale_colour_manual(
    values = c("Actual" = unname(pal["gray"]), "Óptima" = unname(pal["teal"]))
  ) +
  scale_y_continuous(labels = dollar_format(prefix = "$", accuracy = 1)) +
  scale_x_continuous(breaks = c(0.5, 1, 2, 3, 4)) +
  labs(
    title = "El costo cambia el valor del cliente",
    subtitle = "Área sombreada: ganancia de optimizar",
    x = "Costo M (USD por periodo)", y = "LTV (USD)"
  ) +
  theme_mcm(base_size = 12)

p_costo_cortes <- ggplot(
  costo_long, aes(costo_marketing, corte, colour = factor(frecuencia))
) +
  geom_line(linewidth = 1.0) +
  geom_point(size = 1.8) +
  geom_vline(xintercept = 2, linetype = "dotted", colour = pal["coral"]) +
  scale_colour_manual(values = unname(pal[c("navy", "teal", "amber", "coral", "green")])) +
  scale_y_continuous(breaks = c(0, 5, 10, 15, 20, 24)) +
  scale_x_continuous(breaks = c(0.5, 1, 2, 3, 4)) +
  labs(
    title = "Política óptima según el costo",
    subtitle = "A mayor costo, la empresa debe cortar antes",
    x = "Costo M (USD por periodo)", y = "Corte de recencia"
  ) +
  theme_mcm(base_size = 12)

p_costo <- p_costo_ltv + p_costo_cortes + plot_layout(widths = c(1, 1.1))
save_fig(p_costo, "fig_costo", width = 12, height = 4.8)

# ---------------------------------------------------------------------------
# 6. Distribución del LTV individual
# ---------------------------------------------------------------------------
dist <- read_tbl("t14_distribucion_ltv.csv")
mean_ltv <- 74.88
median_ltv <- 44.20

p_dist <- ggplot(dist, aes(punto_medio, conteo)) +
  geom_col(fill = pal["teal"], width = 9.8, colour = "white", linewidth = 0.15) +
  geom_vline(
    xintercept = mean_ltv, colour = pal["coral"],
    linetype = "dashed", linewidth = 0.9
  ) +
  annotate(
    "text", x = mean_ltv + 6, y = 10800,
    label = "Media $74.88", hjust = 0, size = 3.2,
    colour = pal["coral"], family = "Lato"
  ) +
  annotate(
    "label", x = 125, y = 10500, hjust = 0,
    label = "63.6 % en el mínimo\n($44.20, mediana y P5)",
    size = 3.2, fill = "#FFF8E7", colour = pal["navy"],
    linewidth = 0.2, family = "Lato"
  ) +
  annotate(
    "segment", x = 118, y = 10100, xend = 50, yend = 7000,
    arrow = arrow(length = unit(0.12, "inches"), type = "closed"),
    colour = pal["amber"], linewidth = 0.8
  ) +
  coord_cartesian(xlim = c(40, 260), ylim = c(0, 13000)) +
  scale_x_continuous(
    labels = dollar_format(prefix = "$", accuracy = 1),
    breaks = seq(40, 260, 40)
  ) +
  scale_y_continuous(labels = comma_format()) +
  labs(
    title = "La mayoría vale mucho menos que el promedio",
    subtitle = "20 000 clientes simulados · política óptima con M = $2",
    x = "LTV por cliente (USD)", y = "Clientes"
  ) +
  theme_mcm(base_size = 12) +
  theme(legend.position = "none")
save_fig(p_dist, "fig_distribucion", width = 9, height = 5)

# ---------------------------------------------------------------------------
# 7. Supervivencia y compras de la cohorte
# ---------------------------------------------------------------------------
curvas <- read_tbl("t13_curvas_cohorte.csv") %>%
  mutate(
    politica = case_when(
      grepl("Óptima", politica) ~ "Óptima",
      TRUE ~ "Actual"
    )
  )

p_sup <- ggplot(curvas, aes(periodo, supervivencia, colour = politica)) +
  geom_line(linewidth = 1.1) +
  geom_vline(xintercept = 9, linetype = "dotted", colour = pal["gray"]) +
  annotate(
    "text", x = 9.4, y = 0.55,
    label = "corte f = 1", hjust = 0, size = 3.0,
    colour = pal["gray"], family = "Lato"
  ) +
  scale_colour_manual(values = c("Actual" = unname(pal["gray"]), "Óptima" = unname(pal["teal"]))) +
  scale_y_continuous(labels = percent_format(accuracy = 1), limits = c(0, 1.02)) +
  labs(
    title = "Supervivencia de la cohorte",
    subtitle = "Probabilidad de seguir activo al inicio del periodo",
    x = "Periodo", y = NULL
  ) +
  theme_mcm(base_size = 12)

p_comp <- ggplot(curvas, aes(periodo, compras_por_cliente, colour = politica)) +
  geom_line(linewidth = 1.1) +
  scale_colour_manual(values = c("Actual" = unname(pal["gray"]), "Óptima" = unname(pal["teal"]))) +
  labs(
    title = "Compras esperadas por periodo",
    subtitle = "La política óptima concentra el esfuerzo",
    x = "Periodo", y = NULL
  ) +
  theme_mcm(base_size = 12)

p_cohorte <- p_sup + p_comp + plot_layout(guides = "collect") &
  theme(legend.position = "top")
save_fig(p_cohorte, "fig_cohorte", width = 12, height = 4.8)

# ---------------------------------------------------------------------------
# 8. Sensibilidad: costo x descuento y probabilidades de recompra
# ---------------------------------------------------------------------------
sens <- read_tbl("t08_sensibilidad_costo_descuento.csv")

p_heat <- ggplot(sens, aes(descuento, costo_marketing, fill = ltv_optimo)) +
  geom_tile(colour = "white", linewidth = 0.35) +
  geom_contour(
    data = sens, aes(x = descuento, y = costo_marketing, z = ltv_optimo),
    inherit.aes = FALSE, colour = "white", alpha = 0.55,
    linewidth = 0.35, bins = 6
  ) +
  geom_point(
    data = tibble(descuento = 0.03, costo_marketing = 2),
    aes(descuento, costo_marketing), inherit.aes = FALSE,
    shape = 8, size = 4.2, colour = pal["amber"], stroke = 1.2
  ) +
  annotate(
    "text", x = 0.035, y = 2.25,
    label = "caso del paper", hjust = 0, size = 3.0,
    colour = pal["navy"], family = "Lato"
  ) +
  scale_fill_gradientn(
    colours = c("#F7FBFC", "#CFE8E6", "#7FC8C2", "#2A9D8F", "#12344D"),
    labels = dollar_format(prefix = "$", accuracy = 1),
    name = "LTV óptimo"
  ) +
  scale_x_continuous(labels = percent_format(accuracy = 1)) +
  scale_y_continuous(breaks = c(0.5, 1, 1.5, 2, 2.5, 3, 4)) +
  labs(
    title = "LTV óptimo según costo y descuento",
    subtitle = "Cada celda resume una optimización completa",
    x = "Tasa de descuento d", y = "Costo M (USD)"
  ) +
  theme_mcm(base_size = 11) +
  theme(legend.position = "right")

recompra <- read_tbl("t09_barrido_probabilidades.csv")

p_recompra <- ggplot(recompra, aes(multiplicador)) +
  geom_line(aes(y = ltv_optimo, colour = "Óptima"), linewidth = 1.1) +
  geom_point(aes(y = ltv_optimo, colour = "Óptima"), size = 2.2) +
  geom_line(aes(y = ltv_actual, colour = "Actual"), linewidth = 1.0) +
  geom_point(aes(y = ltv_actual, colour = "Actual"), size = 1.8) +
  geom_vline(xintercept = 1, linetype = "dotted", colour = pal["gray"]) +
  scale_colour_manual(values = c("Actual" = unname(pal["gray"]), "Óptima" = unname(pal["teal"]))) +
  scale_y_continuous(labels = dollar_format(prefix = "$", accuracy = 1)) +
  scale_x_continuous(breaks = c(0.8, 0.9, 1.0, 1.1, 1.2)) +
  labs(
    title = "El valor de retener",
    subtitle = "+10 % en recompra → +6.8 % en LTV óptimo",
    x = "Multiplicador de las probabilidades", y = "LTV (USD)"
  ) +
  theme_mcm(base_size = 11)

p_sens <- p_heat + p_recompra + plot_layout(widths = c(1.15, 1))
save_fig(p_sens, "fig_sensibilidad", width = 12, height = 4.9)
