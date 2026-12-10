# GEMINI.md

## SPECLOCK: spec first, code second

For any multi-file change, lock a spec before you touch code. The skill lives
at `.gemini/skills/speclock/SKILL.md` in a project, at
`~/.gemini/skills/speclock/SKILL.md` for a global install, or at
`~/.gemini/extensions/speclock/SKILL.md` when installed as an extension.

### Trigger

Run SPECLOCK for a new feature, app, service, or endpoint; a schema change or
migration; a refactor across files; or any request that spans several files.

Skip it for a one-line typo or bug fix, for a question that needs an
explanation rather than an edit, and whenever the prompt contains
`--skip-speclock`.

### Sequence

1. Recon silently: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`,
   `prisma/schema.prisma`, `supabase/`, `migrations/`, `.github/workflows/`,
   `README.md`. Do not ask what those files already answer.
2. One question per message. Two or three options as `(A)`, `(B)`, `(C)`, one
   marked `(Recommended)` with a reason, plus room for a custom answer. Two or
   three questions for a small feature, five to seven for a full system.
3. Close all six checkpoints: scope and non-goals; users, auth, and
   permissions; data schema and state; edge cases and failure modes (at least
   three); API, CLI, or UI contract; verification command and done criteria.
4. When all six are answered, confirm the decisions and ask for `lock`. On
   `lock`, write `./SPEC.md` from the skill's `assets/SPEC.template.md` with
   `Status: LOCKED`.
5. Run the skill's `scripts/validate_spec.py SPEC.md`. It must print `[PASS]`
   before you continue; on `[FAIL]`, fix the named problem and run it again.
6. Post the locked summary, then wait for `go`. Only `go` starts code.

### Never

- Never edit code while the gate fails.
- Never leave `TBD`, `TODO`, `FIXME`, `[FILL...]`, `???`, or an unresolved
  `<...>` marker in a locked spec.
- Never change a locked decision silently. Get user confirmation, add a
  Decision Log row, update the spec, and rerun the gate.
- Never invent a requirement to avoid asking a question.
