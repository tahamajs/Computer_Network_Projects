Project Snapshot

- Repo type: Monorepo-style coursework repository (assignments, reports, slides).
- Primary tech: LaTeX, TCL/NS2, C/C++, Python, shell scripts.
- This repo uses nearest-wins AGENTS.md: read the AGENTS.md located nearest the file you edit.

Root Setup Commands (copy-paste ready)

- Build a LaTeX report: cd to folder and run: `pdflatex report/report_clean.tex` (or `latexmk -pdf report/report_clean.tex`)
- Run a TCL/NS2 simulation (example): `ns 02_Assignments/CA_phase1/codes/tcp_dumbbell.tcl`
- Run assignment aggregator script: `bash 02_Assignments/CA_phase1/run_all.sh`
- Run a Python utility: `python3 scripts/<script>.py`

Universal Conventions

- Code style: follow local assignment README instructions; prefer readable, documented code; add comments for assumptions.
- Commits: make focused commits per logical change. When adding files, commit them cleanly with a detailed message describing purpose, files added, and rationale.
- Branches/PRs: create a branch per assignment/feature, include Implementation/Results and reproduction steps in PR description.
- PR requirements: build the report and run the included `run_all.sh` or simulate commands and include artifact status (pass/fail).

Security & Secrets

- Never commit tokens, private keys, or exported environment files.
- Use `.env` files locally and list examples as `.env.example` if needed.
- Remove or redact any PII before committing reports or data.

JIT Index (what to open, not paste)

### Top-level entry points

- Root README: `README.md` → overview for the whole repo
- Assignments: `02_Assignments/` → [see 02_Assignments/CA_phase1/AGENTS.md]
- Scripts: `scripts/` → [see scripts/AGENTS.md]
- Course repo: `University_Assignments/COL334-Computer-Networks/` → [see that folder's AGENTS.md]
- Reports: `Reports/` → LaTeX templates and examples

### Quick Find Commands

- Find simulation scripts: `rg -n "\.tcl" 02_Assignments/**`
- Find run scripts: `rg -n "run_all.sh|ns " 02_Assignments/**`
- Find LaTeX files: `rg -n "\\\\documentclass|\\.tex$" -g "02_Assignments/**" Reports/**`
- Find Python helpers: `rg -n "def " scripts/ 03_Past_Courses/ --glob "*.py"`
- Find C/C++ code: `rg -n "int main|#include" 03_Past_Courses/** 02_Assignments/**`

Definition of Done (minimal PR checklist)

- Build steps executed locally (LaTeX compiled, simulations run) with outputs noted.
- New/changed source files committed with descriptive message.
- No secrets committed.
- README or IMPLEMENTATION_CHECK.md updated with reproduction steps.

Links to sub-AGENTS

- `02_Assignments/CA_phase1/AGENTS.md` → details for CA_phase1
- `scripts/AGENTS.md` → details for scripts
- `University_Assignments/COL334-Computer-Networks/AGENTS.md` → course-specific guidance
- `03_Past_Courses/AGENTS.md` → archive navigation tips
  (If you want, I can add more AGENTS.md for other folders like `Reports/` or `Slides/`.)






















