# Tema visual compartido para las figuras de la presentación.
suppressPackageStartupMessages({
  library(ggplot2)
  library(dplyr)
  library(tidyr)
  library(readr)
  library(scales)
  library(patchwork)
})

pal <- c(
  navy = "#12344D",
  teal = "#0F7C7B",
  amber = "#E0A526",
  coral = "#D1495B",
  green = "#5C8D4E",
  gray = "#6B7280",
  light = "#E8EEF3"
)

theme_mcm <- function(base_size = 14, base_family = "Lato") {
  theme_minimal(base_size = base_size, base_family = base_family) +
    theme(
      plot.title = element_text(
        face = "bold", colour = pal["navy"], size = rel(1.18),
        margin = margin(b = 4)
      ),
      plot.subtitle = element_text(
        colour = pal["gray"], size = rel(0.9),
        margin = margin(b = 10)
      ),
      plot.caption = element_text(
        colour = pal["gray"], size = rel(0.72), hjust = 0,
        margin = margin(t = 8)
      ),
      axis.title = element_text(colour = "#374151", size = rel(0.92)),
      axis.text = element_text(colour = "#4B5563", size = rel(0.82)),
      panel.grid.minor = element_blank(),
      panel.grid.major = element_line(colour = "#E5E7EB", linewidth = 0.45),
      legend.position = "top",
      legend.title = element_blank(),
      legend.text = element_text(size = rel(0.82)),
      plot.background = element_rect(fill = "white", colour = NA),
      panel.background = element_rect(fill = "white", colour = NA),
      plot.margin = margin(12, 18, 8, 12)
    )
}

save_fig <- function(plot, name, width = 9, height = 5) {
  dir.create("figures", showWarnings = FALSE)
  ggsave(
    filename = file.path("figures", paste0(name, ".png")),
    plot = plot, width = width, height = height,
    dpi = 220, bg = "white", device = "png"
  )
}
