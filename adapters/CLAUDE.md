# CLAUDE.md

## SPECLOCK

Before any work that touches more than one file, lock a spec first. This repo
uses the SPECLOCK skill.

Read the full rules at `@.claude/skills/speclock/SKILL.md`. If that file is
missing, use `@speclock/SKILL.md` from the checkout.

### When it applies

Applies to: a new feature, app, service, or endpoint; a schema change or
migration; a refactor across files; any change spanning several files.

Does not apply to: a one-line typo or bug fix, an explanation-only question,
or any prompt containing `--skip-speclock`.

### What to do

1. Read the repo before you ask anything. `package.json`, `pyproject.toml`,
   `Cargo.toml`, `go.mod`, `prisma/schema.prisma`, `supabase/`, `migrations/`,
   `.github/workflows/`, `README.md`. Never ask what the code already answers.
2. Ask exactly one question per message. Offer 2 or 3 options as `(A)`, `(B)`,
   `(C)`, mark one `(Recommended)` with a one-line reason, and allow a custom
   answer.
3. Cover six checkpoints: scope and non-goals; users, auth, and permissions;
   data schema and state; edge cases and failure modes (at least three); API,
   CLI, or UI contract; verification command and done criteria.
4. When all six are answered, confirm the decisions and ask for `lock`. On
   `lock`, write `./SPEC.md` from
   `.claude/skills/speclock/assets/SPEC.template.md` with `Status: LOCKED`.
5. Run `.claude/skills/speclock/scripts/validate_spec.py SPEC.md`. It must
   print `[PASS]`; on `[FAIL]`, fix the named problem and run it again.
6. Summarise the locked decisions, then wait for `go`. Only `go` starts code.

### Hard rules

- No code edits before the gate prints `[PASS]` and the user replies `go`.
- No `TBD`, `TODO`, `FIXME`, `[FILL...]`, `???`, or unresolved `<...>` markers
  in a locked spec.
- A locked decision changes only with user confirmation, a Decision Log row,
  an updated spec, and a fresh `[PASS]`. If code started, pause for a new `go`.
- Work outside the spec goes in the Decision Log, or it does not happen.
