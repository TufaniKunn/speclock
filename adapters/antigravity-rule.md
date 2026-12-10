---
trigger: always_on
description: Lock a validated SPEC.md before multi-file code changes.
---

# SPECLOCK

Workspace rule. A validated spec comes before code.

Skill files: `.agents/skills/speclock/SKILL.md` in a project or
`~/.gemini/config/skills/speclock/SKILL.md` for a global install. From the
checkout, use `speclock/SKILL.md`. The template and gate live in the same skill
directory.

## Apply

- new feature, app, service, or endpoint
- schema change or migration
- refactor across files
- any change spanning several files

## Do not apply

- a one-line typo or bug fix
- an explanation-only question
- a prompt containing `--skip-speclock`

## Procedure

1. Recon first: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`,
   `prisma/schema.prisma`, `supabase/`, `migrations/`, `.github/workflows/`,
   `README.md`. Never ask a question the repo answers.
2. One question per message. Options `(A)`, `(B)`, `(C)`, one marked
   `(Recommended)` with a one-line reason, and a custom answer path.
3. Six checkpoints: scope and non-goals; users, auth, and permissions; data
   schema and state; edge cases and failure modes (at least three); API, CLI,
   or UI contract; verification command and done criteria.
4. When all six are answered, confirm the decisions and ask for `lock`. On
   `lock`, write `./SPEC.md` from the skill's template with `Status: LOCKED`.
5. Run the skill's `scripts/validate_spec.py SPEC.md`. Require `[PASS]`; on
   `[FAIL]`, fix the named problem and run it again.
6. Summarise the locked spec, then wait for `go`. Only `go` starts code.

## Limits

No code edits while the gate fails. No `TBD`, `TODO`, `FIXME`, `[FILL...]`,
`???`, or unresolved `<...>` markers in a locked spec. No work outside the
spec. A locked decision changes only with user confirmation, a Decision Log
row, an updated spec, and a fresh `[PASS]`; if code started, pause for a new
`go`.
