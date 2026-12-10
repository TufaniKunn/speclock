# Copilot instructions

## SPECLOCK: lock the spec before the code

For multi-file work, produce `./SPEC.md` and validate it before writing code.
The skill is at `.github/skills/speclock/SKILL.md` in a project or
`~/.copilot/skills/speclock/SKILL.md` for a personal install. From the
checkout, use `speclock/SKILL.md`. The template and gate live in the same skill
directory.

### When this applies

Applies to a new feature, app, service, or endpoint; a schema change or
migration; a refactor that spans files; any change touching several files.

Does not apply to a one-line typo or bug fix, an explanation-only question, or
a prompt containing `--skip-speclock`.

### How to run it

1. Read the project config and schema files before asking anything:
   `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`,
   `prisma/schema.prisma`, `supabase/`, `migrations/`, `.github/workflows/`,
   `README.md`.
2. Ask exactly one question per message. Give 2 or 3 options as `(A)`, `(B)`,
   `(C)`, mark one `(Recommended)` with a one-line reason, and accept a custom
   answer.
3. Cover six checkpoints: scope and non-goals; users, auth, and permissions;
   data schema and state; edge cases and failure modes (at least three); API,
   CLI, or UI contract; verification command and done criteria.
4. When all six are answered, confirm the decisions and ask for `lock`. On
   `lock`, write `./SPEC.md` from the skill's template with `Status: LOCKED`.
5. Run the skill's `scripts/validate_spec.py SPEC.md` and wait for `[PASS]`.
   On `[FAIL]`, fix the named problem and run it again.
6. Print a short summary, then wait for `go`. Only `go` starts code.

### Selected rules

- Suggested code in a comment is not a spec.
- No `TBD`, `TODO`, `FIXME`, `[FILL...]`, `???`, or unresolved `<...>` markers
  in a locked spec.
- Verification steps in the spec are commands, not descriptions.
- A locked decision changes only with user confirmation, a Decision Log row,
  an updated spec, and a fresh `[PASS]`. If code started, pause for a new `go`.
