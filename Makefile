PYTHON ?= .venv/bin/python
UV ?= uv

.PHONY: install test all reproduce experiments simulate

install:
	$(UV) venv --python 3.12 .venv
	$(UV) pip install -e ".[dev]"

test:
	$(PYTHON) -m pytest

all:
	$(PYTHON) scripts/run_all.py

reproduce:
	$(PYTHON) scripts/reproduce_paper.py

experiments:
	$(PYTHON) scripts/run_experiments.py

simulate:
	$(PYTHON) scripts/run_simulation.py

.PHONY: presentation

presentation:
	cd presentation && Rscript R/make_figures.R
	cd presentation && quarto render presentacion.qmd
	cd presentation && CHROME_BIN=$${CHROME_BIN:-google-chrome} ./export_pdf.sh
