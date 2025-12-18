# CA_phase0 — Computer Networks Project (CA0)

## Project summary

This folder contains the deliverables for the Computer Networks course project (CA_phase0). The project implements the assignment described in `description/CN_Fall04_P1.pdf` and documents the design, experiments and results in the `repor/` subfolder. The work focuses on designing and evaluating network behavior and includes diagrams, LaTeX source for the report and final PDFs.

## Authors

- Taha Majlesi
- Kiarash Khorasani

## Repository layout

- `description/` — Assignment statement(s) and installation guides:
  - `CN_Fall04_P1.pdf` — original assignment description.
  - `دستورالعمل نصب نرم افزار سوئیچ p4.pdf` — P4 switch installation instructions (Persian).
- `repor/` — Report sources, figures and generated PDFs/archives:
  - `CN_Proj_CA0/` — LaTeX source and figures (contains `main.tex` and images).
  - `CN_Proj_CA0.pdf` — Final report (PDF).
  - `CN_Proj_CA0.zip` / `CN_CA1_TahaMajlesi_KiarashKhorasani.zip` — packaged project artifacts.
- `README.md` — (this file) introduction and reproduction instructions.

## Goals and deliverables

Primary goals:
- Understand the assignment requirements from `description/CN_Fall04_P1.pdf`.
- Implement the network experiment or topology required by the assignment.
- Produce a written report explaining the design, methodology, results and conclusions.

Deliverables included:
- LaTeX report source: `repor/CN_Proj_CA0/main.tex`
- Report PDF: `repor/CN_Proj_CA0.pdf`
- Figures used in the report: `repor/CN_Proj_CA0/*.png`
- Installation guide for the P4 switch: `description/دستورالعمل نصب نرم افزار سوئیچ p4.pdf`

## Requirements

- A working LaTeX toolchain (pdflatex or latexmk) to build the report.
- Tools required by the assignment (e.g., NS-2 / ns, P4 toolchain) — see the assignment PDF and the P4 installation guide in `description/`.
- Typical Unix-like environment (Linux/macOS). The author used macOS (Darwin).

## How to build the report

1. (Optional) Backup the LaTeX sources before editing:
   cp repor/CN_Proj_CA0/main.tex repor/CN_Proj_CA0/main.tex.bak
2. Change directory to the LaTeX folder:
   cd repor/CN_Proj_CA0
3. Build with pdflatex (run twice for references):
   pdflatex main.tex && pdflatex main.tex
   or with latexmk:
   latexmk -pdf main.tex
4. The produced PDF will be `CN_Proj_CA0.pdf` (or `main.pdf` depending on the texfile).

If you modify sources, re-run the build and check the `.bak` if anything goes wrong.

## P4 switch installation

Follow the step-by-step Persian guide at:
`description/دستورالعمل نصب نرم افزار سوئیچ p4.pdf`

Summary (high level):
- Install required system packages (compiler, protobuf, thrift, pkg-config, etc.).
- Build and install P4Runtime/behavioral-model (bmv2) or other target used in the assignment.
- Verify the switch and control-plane tools are functional before running experiments.

Always follow the PDF for exact commands and prerequisites for your OS. If you need an English translation or automated script, ask and we can add one.

## Reproducing experiments / viewing results

1. Read the assignment description to understand the expected topology and traffic patterns: `description/CN_Fall04_P1.pdf`.
2. Inspect the LaTeX source and images in `repor/CN_Proj_CA0/` to see the exact topology diagrams and parameters used.
3. If there are runnable simulation scripts (none included here), run them according to their README or the assignment instructions. If you want, I can add runnable scripts or a `run_all.sh` wrapper.
4. Open the final report `repor/CN_Proj_CA0.pdf` for methodology, results and discussion.

## Notes on editing and contribution

- Do not commit generated PDFs or large binary artifacts unless necessary. If you change LaTeX sources, keep backups (`.bak`) before automated edits.
- If you add simulation scripts, include a `--smoke` or `--limit` mode for quick verification.
- Follow the repository CLAUDE.md policies (root) for git workflow, formatting, and safety.

## Contact / Questions

If you need further help reproducing the experiments, translating the P4 install guide, or adding automation (build scripts, run wrappers), tell me what you want automated and I will:
- create a runnable `run_all.sh` or Python wrapper,
- add English step-by-step P4 install instructions,
- or add smoke-run scripts for experiments.

---
README generated/updated by assistant on request. If you want a more detailed step-by-step reproduction (including exact commands used to run experiments), tell me which parts you want reproduced and I will add them.

