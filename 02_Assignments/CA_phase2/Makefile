.PHONY: all simulate plots report clean

BASE_DIR := $(shell dirname $(realpath $(firstword $(MAKEFILE_LIST))))
CODE_DIR := $(BASE_DIR)/code
SCRIPTS_DIR := $(CODE_DIR)/scripts
REPORT_DIR := $(BASE_DIR)/report

all: simulate plots report

simulate:
	@echo "Running simulations and analysis..."
	cd $(CODE_DIR) && bash run_complete_analysis.sh

plots:
	@echo "Generating plots (from scripts)..."
	python3 $(SCRIPTS_DIR)/generate_all_plots.py

report:
	@echo "Building LaTeX report (if pdflatex available)..."
	cd $(REPORT_DIR) && pdflatex -interaction=nonstopmode report.tex || true
	cd $(REPORT_DIR) && bibtex report || true
	cd $(REPORT_DIR) && pdflatex -interaction=nonstopmode report.tex || true
	cd $(REPORT_DIR) && pdflatex -interaction=nonstopmode report.tex || true

clean:
	@echo "Cleaning plots, logs, and auxiliary files..."
	rm -rf $(CODE_DIR)/plots/*
	rm -rf $(CODE_DIR)/logs/*
	rm -rf $(CODE_DIR)/results/*
	cd $(REPORT_DIR) && rm -f *.aux *.log *.bbl *.blg *.toc *.out

