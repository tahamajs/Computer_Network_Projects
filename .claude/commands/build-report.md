Build and verify the course LaTeX report safely.

Usage:

1. Backup original source:
   cp 02_Assignments/CA_phase1/report/report_per.tex{,.bak}
2. Run the masking wrapper in dry-run and inspect diffs:
   python3 scripts/latex_lr_wrapper.py --dry-run
3. If acceptable, run wrapper to produce `report_per_lr.tex`:
   python3 scripts/latex_lr_wrapper.py
4. Run fixer on the produced file:
   python3 scripts/fix_lr_artifacts.py 02_Assignments/CA_phase1/report/report_per_lr.tex
5. Compile with XeLaTeX (run twice to resolve refs):
   xelatex report_per_lr.tex && xelatex report_per_lr.tex
6. If compile errors occur, revert to backup and open an issue describing the problem.

Notes:

- Always create backups before running automated wrapper/fixer.
- Prefer manual review for complex macros or tables.






















