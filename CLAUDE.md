# CN — Project CLAUDE.md (root)

## Overview

- **Type**: Academic course materials repository (mono-repo like layout)
- **Stack**: Python, LaTeX, P4, NS-2 (Tcl), C++/Qt, shell scripts
- **Architecture**: Collection of assignments, experiments, scripts and reports. Each assignment is self-contained; some shared scripts live in `scripts/`.
- **Team**: Individual / small study group

This CLAUDE.md is the authoritative, project-level policy for Claude Code in this repository.
It MUST be treated as an immutable set of rules and guidance for any automated agent operating here.
Subdirectory CLAUDE.md files may extend these rules for local contexts.

---

## Universal Development Rules (MUST / SHOULD / MUST NOT)

### Code Quality (MUST)

- **MUST** keep all edits to LaTeX sources backed up before automated changes (create `.bak` or commit).
- **MUST** include clear commit messages that explain "why" not just "what".
- **MUST** run any automated formatter (Python: `black`/`ruff` where available) after Python edits.
- **MUST** run smoke tests before executing long-running experiments.
- **MUST NOT** commit secrets, private keys, or credentials to git.

### Best Practices (SHOULD)

- **SHOULD** prefer safe, masking-based transformations for LaTeX (use `scripts/latex_lr_wrapper.py`).
- **SHOULD** keep generated artifacts (PDFs, large result sets) out of git unless intentional.
- **SHOULD** co-locate small tests with code where present (e.g., webserver tests in HW2).
- **SHOULD** add a small smoke-run flag to all heavy experiment invocations.

### Anti-Patterns (MUST NOT)

- **MUST NOT** run destructive shell commands without explicit confirmation (examples: `rm -rf`, `git push --force`).
- **MUST NOT** overwrite original LaTeX sources without creating a `.bak` or preserving a git commit.
- **MUST NOT** rely on regex-only wrappers for LaTeX without masking; this causes broken output.

---

## Core Commands (Project-level)

### Development

- `python3 -m pip install -r requirements.txt` — install Python deps (if requirements exist)
- `./run_all.sh` — run assignment-specific pipeline (read header before executing)
- `scripts/latex_lr_wrapper.py` — safer wrapper for `\lr{}` wrapping (dry-run by default)
- `scripts/wrap_english_lr.py` — heuristic wrapper (use with caution)

### Quality Gates (run before PR)

```bash
# Example (local checklist)
# 1) Backup LaTeX
cp 02_Assignments/CA_phase1/report/report_per.tex{,.bak}
# 2) Lint & format python if available
# black . && ruff check .
# 3) Run smoke experiments
# python3 02_Assignments/CA_phase1/run_experiments.py --smoke
```

---

## Project Structure (high-level)

- `01_Study_Materials/` — Books, slides, lecture notes
- `02_Assignments/` — Homeworks and computer assignments (CA_phase1, CA1, HW2, etc.)
  - `CA_phase1/` — NS-2 dumbbell simulations, report sources and helper tools
- `03_Past_Courses/` — Archive of past materials
- `scripts/` — Helper Python scripts for LaTeX and processing
- `Reports/`, `results/` — Outputs, plots, generated artifacts

Each major directory SHOULD contain a local `CLAUDE.md` for specific guidance (see "Directory-Specific CLAUDE.md" section).

---

## Quick Find Commands (JIT index)

### Code Navigation (examples that work in this repo)

```bash
# Find LaTeX report sources
rg -n "report_per.tex" .

# Find tcp dumbbell simulation scripts
rg -n "tcp_dumbbell.tcl" 02_Assignments -S

# Find Python wrapper scripts
rg -n "latex_lr_wrapper.py" scripts -S
```

### Experiment & Results

```bash
# Run a smoke experiment (recommended)
python3 02_Assignments/CA_phase1/run_experiments.py --smoke

# Analyze a result
python3 02_Assignments/CA_phase1/analyze_trace.py results_smoke/
```

---

## Security & Secrets

### Secrets Management

- **NEVER** commit tokens, API keys, or credentials to the repository.
- Use local `.env` files ignored by git and CI secrets in the pipeline.
- PII or student-identifying data MUST be redacted before sharing results.

### Safe Operations

- Always review generated bash commands before execution.
- Confirm before: `git push --force`, `rm -rf`, or database/schema destructive operations.
- Use smoke runs for experiments before full runs.

---

## Git Workflow

- Branch from `main` for features: `feature/<short-description>`
- Use Conventional Commits: `feat:`, `fix:`, `docs:`, `chore:`, `refactor:`
- PRs SHOULD include: passing tests (if any), description of changes, and a smoke-run summary for experiments
- Avoid pushing large generated artifacts; use releases or external storage for large results.

---

## Testing Strategy

- Unit tests: Where present, run them locally (example: `02_Assignments/Homeworks/HW2/test_client.py`)
- Experiment tests: Provide a `--smoke` or `--limit` mode when running long experiments
- New scripts that change report sources MUST include a dry-run mode and human review

---

## Available Tools & Permissions

### Tools commonly available

- Standard shell utilities (`rg`, `git`, `python3`, `make`)
- Local Python environment (3.8+)
- P4/Mininet tooling in CA1 directories (use with caution)

### Default Tool Permissions (for Claude Code)

- ✅ Read any file
- ✅ Run read-only shell commands and linters
- ✅ Run smoke experiments (time-limited)
- ✅ Run Python scripts in dry-run or test mode
- ✅ Create backups for files before editing them
- ❌ Do not edit `.env*`, `.key`, or secrets files without explicit permission
- ❌ Do not force-push or delete large directories without confirmation
- ❌ Do not run full-length experiments on limited machines without explicit permission

---

## Hooks & Automation (high-level guidance)

- PreToolUse hooks MUST:

  - Block dangerous shell patterns and require human confirmation
  - When editing LaTeX (`*.tex`), ensure a `.bak` is created and run wrapper in dry-run first

- PostToolUse hooks SHOULD:
  - Auto-format Python files (if `black` is available)
  - Auto-run smoke tests for changed experiment scripts
  - Run local test for changed test files (`*.py` tests)

Concrete hook configuration lives in `.claude/settings.json`.

---

## Directory-Specific CLAUDE.md (where to look)

- `02_Assignments/CLAUDE.md` — Assignment-wide policies and artifact handling
- `02_Assignments/CA_phase1/CLAUDE.md` — NS-2 experiment rules (smoke-run, results location)
- `02_Assignments/Homeworks/HW2/CLAUDE.md` — Webserver homework specifics and tests
- `02_Assignments/Computer_Assignments/CA1/CLAUDE.md` — P4/Mininet safe usage
- `scripts/CLAUDE.md` — Scripts usage rules and protected commands

If a directory lacks a `CLAUDE.md`, treat the root CLAUDE.md as authoritative.

---

## Maintenance & Memory

- Use `#` notes during sessions to store ephemeral memories for the agent.
- Review and update CLAUDE.md files monthly or when processes change.
- Keep instructions modular to avoid instruction bleeding.

---

## Contact & Start Here

Start in `02_Assignments/CA_phase1/` for simulation work or `scripts/` for LaTeX processing.
If you want me to proceed and create directory-specific CLAUDE.md files, say "create subdirectory CLAUDE.md".






















