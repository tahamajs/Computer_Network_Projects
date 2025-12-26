PY=python3
ROOT_DIR=$(shell pwd)
REPORT_DIR=$(ROOT_DIR)/report
CODE_DIR=$(ROOT_DIR)/code
TRACES_DIR=$(CODE_DIR)/traces

.PHONY: all traces parse plots ml dv build_dv clean organize

all: traces parse plots ml dv

traces:
	$(PY) $(REPORT_DIR)/generate_synthetic_traces.py --speeds 0 5 10 20 --seeds 1 2 3 --sim-time 200 --output-dir $(TRACES_DIR)

parse:
	$(PY) $(REPORT_DIR)/parse_traces.py $(TRACES_DIR) 200

plots:
	# try advanced plots, fallback to simple plots
	@if $(PY) -c "import seaborn" 2>/dev/null; then \
		$(PY) $(REPORT_DIR)/generate_plots.py --results $(REPORT_DIR)/results.csv --output-dir $(REPORT_DIR); \
	else \
		$(PY) $(REPORT_DIR)/simple_plots.py; \
	fi

ml:
	# try full ML analyzer, otherwise run lightweight
	@if $(PY) -c "import sklearn" 2>/dev/null; then \
		$(PY) $(REPORT_DIR)/ml_performance_analyzer.py --data $(REPORT_DIR)/results.csv; \
	else \
		$(PY) $(REPORT_DIR)/simple_ml_analysis.py; \
	fi

build_dv:
	g++ -std=c++17 -O2 $(CODE_DIR)/distance_vector.cpp -o $(CODE_DIR)/distance_vector || true

dv: build_dv
	$(CODE_DIR)/distance_vector $(CODE_DIR)/sample_topo.txt --poison --max-iter 50 || true

clean:
	rm -rf $(TRACES_DIR)/*.tr $(REPORT_DIR)/*.png $(REPORT_DIR)/results.csv ml_analysis_summary.json $(CODE_DIR)/dv_results.json

organize:
	bash scripts/organize.sh

report: all
	@echo "Report build complete. See $(REPORT_DIR)/final_report_complete.md"
















