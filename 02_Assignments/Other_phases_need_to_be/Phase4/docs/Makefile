# Makefile for Phase4 LaTeX Report

# LaTeX compiler
LATEX = pdflatex
BIBTEX = bibtex

# Main document
TARGET = rep.pdf
SOURCE = rep.tex
BIBFILE = references.bib

.PHONY: all clean view help

all: $(TARGET)

$(TARGET): $(SOURCE) $(BIBFILE)
	$(LATEX) $(SOURCE)
	$(BIBTEX) rep
	$(LATEX) $(SOURCE)
	$(LATEX) $(SOURCE)
	@echo "Report compiled successfully: $(TARGET)"

view: $(TARGET)
	open $(TARGET) || xdg-open $(TARGET) || start $(TARGET)

clean:
	rm -f *.aux *.bbl *.blg *.fdb_latexmk *.fls *.log *.synctex.gz *.toc *.out *.dvi
	rm -f $(TARGET)

help:
	@echo "Phase4 Report Build System"
	@echo ""
	@echo "Targets:"
	@echo "  all     - Build the complete report (default)"
	@echo "  view    - Build and open the PDF"
	@echo "  clean   - Remove all generated files"
	@echo "  help    - Show this help"
	@echo ""
	@echo "Requirements:"
	@echo "  - LaTeX distribution (TeX Live, MacTeX, etc.)"
	@echo "  - pdflatex and bibtex commands"
	@echo ""
	@echo "Usage:"
	@echo "  make all    # Build report"
	@echo "  make view   # Build and view"
	@echo "  make clean  # Clean up"
