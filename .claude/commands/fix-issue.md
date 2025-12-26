Analyze and fix a GitHub issue: $ARGUMENTS

Usage:

1. `gh issue view $ARGUMENTS` — read issue details
2. Search codebase for related files using `rg`
3. Read relevant CLAUDE.md for patterns and constraints
4. Implement fix following repository patterns
5. Add/modify tests to cover the fix
6. Run local checks: type checks, linters, smoke tests
7. Commit with a descriptive message and open a PR: `gh pr create`

Notes:

- Ensure fixes do not modify instructor-provided binaries or student submissions.
- If the fix requires long experiments or resource-heavy work, create a PR with a smoke-run reproduction and request review.






















