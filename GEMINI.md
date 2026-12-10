# SPECLOCK

This Gemini CLI extension supplies the SPECLOCK skill. The full instructions
are in `~/.gemini/extensions/speclock/SKILL.md`; read them before the first
question. The template is at `~/.gemini/extensions/speclock/assets/SPEC.template.md`
and the gate is at `~/.gemini/extensions/speclock/scripts/validate_spec.py`.

## Trigger

Use SPECLOCK for a new feature, app, service, or endpoint; a schema change or
migration; a refactor across files; or any request that spans several files.

Skip it for a one-line typo or bug fix, for a question that needs an
explanation rather than an edit, and whenever the prompt contains
`--skip-speclock`.

## Sequence

1. Recon silently: `package.json`, `pyproject.toml`, `Cargo.toml`, `go.mod`,
   `prisma/schema.prisma`, `supabase/`, `migrations/`, `.github/workflows/`,
   `README.md`. Do not ask what those files already answer.
2. Ask exactly one question per message. Offer 2 or 3 options as `(A)`, `(B)`,
   `(C)`, mark one `(Recommended)` with a reason, and leave room for a custom
   answer. Two or three questions for a small feature, five to seven for a full
   system.
3. Close all six checkpoints: scope and non-goals; users, auth, and
   permissions; data schema and state; edge cases and failure modes (at least
   three); API, CLI, or UI contract; verification command and done criteria.
4. Post a short confirmation of the decisions, non-goals, edge cases, and
   verification command, then ask the user to reply `lock`. Do not write
   `SPEC.md` before that reply.
5. On `lock`, write `./SPEC.md` from the template, set `Status: LOCKED`, remove
   every `<...>` marker, and run:

       python3 ~/.gemini/extensions/speclock/scripts/validate_spec.py SPEC.md
       python ~/.gemini/extensions/speclock/scripts/validate_spec.py SPEC.md   # Windows

   Fix every `[FAIL]` and run it again. Never call the spec locked while the
   gate fails.
6. On `[PASS]`, post the locked summary, then wait for `go`. Only `go` starts
   code. `lock` authorises the spec file only.

## Never

- Never edit code while the gate fails or before the user replies `go`.
- Never leave `TBD`, `TODO`, `FIXME`, `[FILL...]`, `???`, or an unresolved
  `<...>` marker in a locked spec. The gate also rejects empty required
  sections.
- Never change a locked decision silently. Get user confirmation, set the
  status to `DRAFT`, add a Decision Log row, update the spec, set `LOCKED`, and
  rerun the gate. If code started, pause for a new `go`.
- Never invent a requirement to avoid asking a question.
