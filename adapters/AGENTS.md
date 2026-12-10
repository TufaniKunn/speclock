# AGENTS.md

## SPECLOCK

Rule: a written, validated spec comes before multi-file code changes.

Skill files: `.agents/skills/speclock/SKILL.md` in a project or
`~/.agents/skills/speclock/SKILL.md` for a global install. From the checkout,
use `speclock/SKILL.md`. The template and gate live in the same skill
directory.

### In scope

- new feature, app, service, or endpoint
- schema change or migration
- refactor across files
- any change spanning several files

### Out of scope

- a one-line typo or bug fix
- an explanation-only question
- any prompt containing `--skip-speclock`

### Procedure

1. Recon before questions. Check `package.json`, `pyproject.toml`,
   `requirements.txt`, `Cargo.toml`, `go.mod`, `prisma/schema.prisma`,
   `supabase/`, `migrations/`, `docker-compose.yml`, `.github/workflows/`,
   `README.md`. Do not ask what the repo already answers.
2. Ask one question per message. Options `(A)`, `(B)`, `(C)`, one marked
   `(Recommended)` with a one-line reason, plus a custom answer path.
3. Cover six checkpoints: scope and non-goals; users, auth, and permissions;
   data schema and state; edge cases and failure modes (at least three); API,
   CLI, or UI contract; verification command and done criteria.
4. When all six are answered, confirm the decisions and ask for `lock`. On
   `lock`, create `./SPEC.md` from the skill's `assets/SPEC.template.md` with
   `Status: LOCKED` and no `<...>` markers.
5. Run the skill's `scripts/validate_spec.py SPEC.md` and require `[PASS]`. On
   `[FAIL]`, fix the named problem and run it again.
6. Summarise the locked decisions, then wait for `go`. Only `go` starts code.

### Notes for Codex

- Keep the interrogation to one question per turn, even when several
  checkpoints are open.
- Put any assumption you had to make in the Decision Log, not in the code.
- Run the verification command from the spec, not an improvised one.
- After lock, a decision change needs user confirmation, a Decision Log row,
  an updated spec, and a fresh `[PASS]`. If code started, pause for a new `go`.
