Package Identity

- What: CA_phase1 contains code, simulation scripts, reports and run orchestration for the CA phase1 assignment.
- Primary tech: NS2 (.tcl), LaTeX, shell scripts, C/C++ / Python snippets.

Setup & Run (copy-paste)

- Prepare: ensure ns (NS2) and LaTeX tools installed (e.g., `brew install ns2 mactex` or distro equivalents).
- Run full assignment script: `bash 02_Assignments/CA_phase1/run_all.sh`
- Run an NS2 simulation manually: `ns 02_Assignments/CA_phase1/codes/tcp_dumbbell.tcl`
- Build report PDF: `pdflatex 02_Assignments/CA_phase1/report/report_clean.tex` (repeat twice or use `latexmk -pdf`)
- Quick view (macOS): `open 02_Assignments/CA_phase1/report/report_clean.pdf`

Patterns & Conventions (most important)

- Folder layout (typical):

  - `02_Assignments/CA_phase1/codes/` → simulation scripts and code (TCL, C/C++)
  - `02_Assignments/CA_phase1/report/` → LaTeX source and figures (report_clean.tex)
  - `02_Assignments/CA_phase1/IMPLEMENTATION_CHECK.md` → checks and short instructions
  - `02_Assignments/CA_phase1/run_all.sh` → orchestrates runs and builds

- ✅ DO: Keep simulation scripts in `codes/` and mark inputs/outputs clearly
  - example: `02_Assignments/CA_phase1/codes/tcp_dumbbell.tcl`
- ✅ DO: Put reproducible run steps in `IMPLEMENTATION_CHECK.md` and `run_all.sh`
  - example: `02_Assignments/CA_phase1/IMPLEMENTATION_CHECK.md`
- ✅ DO: Store LaTeX source in `report/` and generated PDFs outside source (ignore or keep them out of commits)
  - example: `02_Assignments/CA_phase1/report/report_clean.tex`
- ❌ DON'T: Commit large generated PDFs or binary simulation outputs without reason — add `.gitignore` entries
- ❌ DON'T: Mix scripts or helper binaries into `codes/` root; keep them in `codes/tools/` or `scripts/`

Touch Points / Key Files

- `02_Assignments/CA_phase1/run_all.sh` — main orchestration script
- `02_Assignments/CA_phase1/IMPLEMENTATION_CHECK.md` — short reproduction checklist
- `02_Assignments/CA_phase1/codes/tcp_dumbbell.tcl` — sample NS2 simulation
- `02_Assignments/CA_phase1/report/report_clean.tex` — LaTeX master file

JIT Index Hints (search and inspection)

- Find simulations: `rg -n "\.tcl" 02_Assignments/CA_phase1/`
- Find orchestration: `rg -n "run_all\.sh|IMPLEMENTATION_CHECK" 02_Assignments/CA_phase1/ -S`
- Find LaTeX master: `rg -n "\\\\documentclass|report_clean.tex" 02_Assignments/CA_phase1/`
- Inspect a file quickly in shell: `sed -n '1,120p' 02_Assignments/CA_phase1/codes/tcp_dumbbell.tcl`

Common Gotchas

- NS2 environment: ensure `ns` is in PATH; missing ns will silently fail tcl runs.
- LaTeX figures: run pdflatex twice when references are used, or use `latexmk -pdf`.
- Many assignment folders contain archives — expand before running if code is zipped.

Pre-PR Checks

- `bash 02_Assignments/CA_phase1/run_all.sh && pdflatex 02_Assignments/CA_phase1/report/report_clean.tex`






















