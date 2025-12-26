Perform a comprehensive code review of recent changes.

Steps:

1. Check changes against project CLAUDE.md for conventions and security rules.
2. Verify LaTeX edits have backups and did not introduce `\lr{}` issues.
3. Verify Python changes are formatted and linted (black/ruff) where available.
4. Ensure tests (if any) were added/updated and run locally.
5. Check for dangerous shell commands in diffs (rm -rf, git push --force, system-wide changes).
6. Validate that generated artifacts are not accidentally committed.
7. Provide actionable feedback with file and line references.

Output:

- Summary of issues (severity: CRITICAL/HIGH/MEDIUM/LOW)
- Concrete actionable items with file paths and line ranges.






















