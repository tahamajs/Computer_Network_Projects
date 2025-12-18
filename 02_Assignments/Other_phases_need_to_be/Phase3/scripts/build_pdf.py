#!/usr/bin/env python3
"""
Build PDF or HTML from final report Markdown.
Tries pandoc -> pdflatex; falls back to HTML.
Usage: python build_pdf.py final_report_complete.md
"""
import subprocess
import sys
from pathlib import Path

if len(sys.argv) < 2:
    print("Usage: build_pdf.py <markdown-file>")
    sys.exit(1)

md = Path(sys.argv[1])
if not md.exists():
    print(f"File not found: {md}")
    sys.exit(1)

out_pdf = md.with_suffix(".pdf")
out_html = md.with_suffix(".html")

# Try pandoc -> pdf
try:
    # first try direct pdf engine
    subprocess.run(["pandoc", str(md), "-o", str(out_pdf)], check=True)
    print(f"Wrote PDF: {out_pdf}")
    sys.exit(0)
except Exception as e:
    print("Pandoc->PDF failed or pandoc not installed; falling back to HTML", e)

# Fallback: generate HTML
try:
    subprocess.run(["pandoc", str(md), "-o", str(out_html)], check=True)
    print(f"Wrote HTML: {out_html}")
    sys.exit(0)
except Exception as e:
    print("Pandoc->HTML failed or pandoc not installed", e)
    print("Final report remains as Markdown:", md)
    sys.exit(1)

